"""
Fine-tuning trainer with LoRA support.
Handles model loading, dataset preparation, training, and saving.
"""
import os
import json
import time
from typing import Dict, Any, Optional, List
from pathlib import Path
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    DataCollatorWithPadding
)
from peft import LoraConfig, get_peft_model, TaskType, PeftModel
from datasets import Dataset as HFDataset

from app.finetuning.datasets_registry import load_dataset_data, get_dataset
from app.finetuning.models_registry import get_model
from app.finetuning.training_config import get_hyperparams_for_model
from app.finetuning.progress_tracker import (
    TrainingProgress,
    TrainingStatus,
    TrainingStep,
    progress_manager
)
from app.utils import logger


# Output directory for fine-tuned models
FINETUNED_MODELS_DIR = Path(__file__).parent.parent.parent / "storage" / "finetuned_models"
FINETUNED_MODELS_DIR.mkdir(parents=True, exist_ok=True)


class FineTuningTrainer:
    """Handles fine-tuning of models with LoRA adapters."""
    
    def __init__(self):
        self._training_tasks = {}
    
    async def start_training(
        self,
        job_id: str,
        model_id: str,
        dataset_id: str
    ) -> TrainingProgress:
        """Start a fine-tuning job."""
        try:
            # Create progress tracker
            progress = progress_manager.create_job(job_id, model_id, dataset_id)
            progress.start()
            
            # Get model and dataset info
            model_info = get_model(model_id)
            dataset_info = get_dataset(dataset_id)
            
            progress.update(
                status=TrainingStatus.DOWNLOADING_MODEL,
                step="Downloading model weights",
                log=f"Loading model: {model_info['name']}"
            )
            
            # Run training in background thread to not block
            import threading
            training_thread = threading.Thread(
                target=self._run_training,
                args=(progress, job_id, model_id, dataset_id, model_info, dataset_info),
                daemon=True
            )
            training_thread.start()
            self._training_tasks[job_id] = training_thread

            return progress

        except Exception as e:
            logger.error(f"Failed to start training: {e}")
            if 'progress' in locals():
                progress.fail(str(e))
            raise

    def _run_training(
        self,
        progress: TrainingProgress,
        job_id: str,
        model_id: str,
        dataset_id: str,
        model_info: Dict[str, Any],
        dataset_info: Dict[str, Any]
    ):
        """Execute the training process."""
        try:
            # Step 1: Load dataset
            progress.update(
                status=TrainingStatus.LOADING_DATASET,
                step="Loading and inspecting dataset",
                log=f"Loading dataset: {dataset_info['name']}"
            )
            raw_data = load_dataset_data(dataset_id)
            progress.update(log=f"Loaded {len(raw_data)} samples")
            
            # Step 2: Preprocess data
            progress.update(
                status=TrainingStatus.PREPROCESSING,
                step="Tokenizing and preprocessing data",
                log="Preprocessing dataset..."
            )
            
            # Load tokenizer
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
            
            # Prepare dataset based on task type
            task_type = model_info["type"]
            
            if task_type == "text_generation":
                train_dataset = self._prepare_text_generation_dataset(
                    raw_data, tokenizer, dataset_info
                )
            elif task_type == "text_classification":
                train_dataset, num_labels = self._prepare_classification_dataset(
                    raw_data, tokenizer, dataset_info
                )
            else:
                raise ValueError(f"Unsupported task type: {task_type}")
            
            progress.update(log=f"Preprocessed {len(train_dataset)} samples")
            
            # Step 3: Load model and apply LoRA
            progress.update(
                status=TrainingStatus.APPLYING_LORA,
                step="Applying LoRA adapters",
                log="Loading model and applying LoRA adapters..."
            )
            
            # Get hyperparameters
            hyperparams = get_hyperparams_for_model(task_type)
            
            # Load model
            if task_type == "text_generation":
                model = AutoModelForCausalLM.from_pretrained(
                    model_id,
                    dtype=torch.float32,
                    device_map="cpu"
                )
            elif task_type == "text_classification":
                model = AutoModelForSequenceClassification.from_pretrained(
                    model_id,
                    num_labels=num_labels,
                    dtype=torch.float32,
                    device_map="cpu"
                )
            
            # Apply LoRA
            lora_config = LoraConfig(
                r=hyperparams["lora_r"],
                lora_alpha=hyperparams["lora_alpha"],
                lora_dropout=hyperparams["lora_dropout"],
                target_modules=model_info["lora_config"]["target_modules"],
                bias="none",
                task_type=TaskType.CAUSAL_LM if task_type == "text_generation" else TaskType.SEQ_CLS
            )
            
            model = get_peft_model(model, lora_config)
            trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
            total_params = sum(p.numel() for p in model.parameters())
            
            progress.update(
                log=f"LoRA applied: {trainable_params:,} trainable params out of {total_params:,} total"
            )
            
            # Step 4: Training
            progress.update(
                status=TrainingStatus.TRAINING,
                step="Starting training",
                log=f"Training for {hyperparams['num_train_epochs']} epochs..."
            )
            progress.total_epochs = hyperparams["num_train_epochs"]
            
            # Custom callback to track progress
            from transformers import TrainerCallback
            
            class ProgressCallback(TrainerCallback):
                def __init__(self, progress_tracker: TrainingProgress):
                    self.progress = progress_tracker

                def on_epoch_end(self, args, state, control, **kwargs):
                    epoch = state.epoch or 0
                    self.progress.current_epoch = int(epoch)
                    self.progress.update(
                        epoch=int(epoch),
                        log=f"Completed epoch {int(epoch)}/{self.progress.total_epochs}"
                    )

                def on_log(self, args, state, control, logs=None, **kwargs):
                    if logs and "loss" in logs:
                        loss = logs["loss"]
                        self.progress.current_loss = loss
                        self.progress.update(
                            loss=loss,
                            log=f"Loss: {loss:.4f}"
                        )
            
            # Training arguments
            output_dir = FINETUNED_MODELS_DIR / job_id
            total_steps = len(train_dataset) // (hyperparams["per_device_train_batch_size"] * hyperparams["gradient_accumulation_steps"])
            warmup_steps = max(1, int(total_steps * 0.1))
            
            training_args = TrainingArguments(
                output_dir=str(output_dir),
                num_train_epochs=hyperparams["num_train_epochs"],
                per_device_train_batch_size=hyperparams["per_device_train_batch_size"],
                gradient_accumulation_steps=hyperparams["gradient_accumulation_steps"],
                learning_rate=hyperparams["learning_rate"],
                weight_decay=hyperparams["weight_decay"],
                warmup_steps=warmup_steps,
                logging_steps=hyperparams["logging_steps"],
                save_steps=hyperparams["save_steps"],
                eval_strategy="no",
                fp16=hyperparams["fp16"],
                report_to="none",
                disable_tqdm=True,
                save_strategy="epoch",
                dataloader_pin_memory=False
            )
            
            # Create trainer
            if task_type == "text_generation":
                data_collator = DataCollatorForLanguageModeling(
                    tokenizer=tokenizer,
                    mlm=False
                )
            else:
                data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

            trainer = Trainer(
                model=model,
                args=training_args,
                train_dataset=train_dataset,
                data_collator=data_collator
            )
            
            # Add progress callback
            trainer.add_callback(ProgressCallback(progress))
            
            # Train
            train_result = trainer.train()
            
            # Step 5: Save model
            progress.update(
                status=TrainingStatus.SAVING,
                step="Saving fine-tuned model",
                log="Saving model and tokenizer..."
            )
            
            model.save_pretrained(str(output_dir))
            tokenizer.save_pretrained(str(output_dir))
            
            # Save training metadata
            metadata = {
                "job_id": job_id,
                "model_id": model_id,
                "dataset_id": dataset_id,
                "training_time": train_result.metrics.get("train_runtime", 0),
                "final_loss": train_result.metrics.get("train_loss", 0),
                "epochs": hyperparams["num_train_epochs"],
                "samples": len(train_dataset),
                "created_at": time.time()
            }
            
            with open(output_dir / "training_metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Step 6: Merge LoRA adapters (optional, for easier deployment)
            progress.update(
                status=TrainingStatus.MERGING_ADAPTER,
                step="Merging LoRA adapters",
                log="Creating merged model for deployment..."
            )
            
            # Create merged directory
            merged_dir = output_dir / "merged"
            merged_dir.mkdir(exist_ok=True)
            
            # Load base model and merge with LoRA
            if task_type == "text_generation":
                base_model = AutoModelForCausalLM.from_pretrained(model_id)
            else:
                base_model = AutoModelForSequenceClassification.from_pretrained(
                    model_id,
                    num_labels=num_labels
                )
            
            # Merge LoRA weights
            merged_model = PeftModel.from_pretrained(base_model, str(output_dir))
            merged_model = merged_model.merge_and_unload()
            
            # Save merged model
            merged_model.save_pretrained(str(merged_dir))
            tokenizer.save_pretrained(str(merged_dir))
            
            # Save merged metadata
            with open(merged_dir / "training_metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Complete
            training_metrics = {
                "final_loss": train_result.metrics.get("train_loss", 0),
                "training_time": train_result.metrics.get("train_runtime", 0),
                "samples_trained": len(train_dataset),
                "epochs_completed": hyperparams["num_train_epochs"],
                "model_size_mb": self._get_directory_size_mb(output_dir),
                "merged_model_size_mb": self._get_directory_size_mb(merged_dir)
            }
            
            progress.complete(training_metrics)
            logger.info(f"Training completed for job {job_id}")
            
        except Exception as e:
            logger.error(f"Training failed: {e}", exc_info=True)
            progress.fail(str(e))
    
    def _prepare_text_generation_dataset(
        self,
        raw_data: List[Dict[str, Any]],
        tokenizer: AutoTokenizer,
        dataset_info: Dict[str, Any]
    ) -> HFDataset:
        """Prepare dataset for text generation."""
        format_type = dataset_info.get("format_type", "text_only")
        
        texts = []
        for item in raw_data:
            if format_type == "input_output":
                # Combine input and output with a separator
                text = f"### Input: {item['input']}\n### Output: {item['output']}"
            else:
                text = item["text"]
            texts.append(text)
        
        # Tokenize
        tokenized = tokenizer(
            texts,
            truncation=True,
            padding="max_length",
            max_length=128,
            return_tensors="pt"
        )
        
        # Convert to HuggingFace Dataset
        dataset = HFDataset.from_dict({
            "input_ids": tokenized["input_ids"].tolist(),
            "attention_mask": tokenized["attention_mask"].tolist()
        })
        
        return dataset
    
    def _prepare_classification_dataset(
        self,
        raw_data: List[Dict[str, Any]],
        tokenizer: AutoTokenizer,
        dataset_info: Dict[str, Any]
    ) -> tuple:
        """Prepare dataset for classification."""
        texts = [item["text"] for item in raw_data]
        
        # Create label mapping
        labels_set = sorted(set(item["label"] for item in raw_data))
        label_to_id = {label: i for i, label in enumerate(labels_set)}
        labels = [label_to_id[item["label"]] for item in raw_data]
        
        # Tokenize
        tokenized = tokenizer(
            texts,
            truncation=True,
            padding="max_length",
            max_length=128,
            return_tensors="pt"
        )
        
        # Convert to HuggingFace Dataset
        dataset = HFDataset.from_dict({
            "input_ids": tokenized["input_ids"].tolist(),
            "attention_mask": tokenized["attention_mask"].tolist(),
            "labels": labels
        })
        
        return dataset, len(labels_set)
    
    def _get_directory_size_mb(self, directory: Path) -> float:
        """Get directory size in MB."""
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(directory):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if os.path.exists(fp):
                    total_size += os.path.getsize(fp)
        return total_size / (1024 * 1024)
    
    def get_training_progress(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get current training progress."""
        progress = progress_manager.get_job(job_id)
        if progress:
            return progress.to_dict()
        return None
    
    def cancel_training(self, job_id: str) -> bool:
        """Cancel a training job."""
        progress = progress_manager.get_job(job_id)
        if progress and progress.status not in {TrainingStatus.COMPLETED, TrainingStatus.FAILED}:
            progress.cancel()
            return True
        return False
    
    def get_completed_models(self) -> List[Dict[str, Any]]:
        """Get list of completed fine-tuned models."""
        models = []
        if not FINETUNED_MODELS_DIR.exists():
            return models
        
        for job_dir in FINETUNED_MODELS_DIR.iterdir():
            if job_dir.is_dir():
                metadata_file = job_dir / "training_metadata.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    models.append({
                        "job_id": job_dir.name,
                        "model_id": metadata.get("model_id"),
                        "dataset_id": metadata.get("dataset_id"),
                        "training_time": metadata.get("training_time", 0),
                        "final_loss": metadata.get("final_loss", 0),
                        "created_at": metadata.get("created_at", 0),
                        "status": "completed"
                    })
        
        return models
    
    def get_model_download_path(self, job_id: str, merged: bool = False) -> Optional[Path]:
        """Get download path for a fine-tuned model."""
        base_path = FINETUNED_MODELS_DIR / job_id
        if merged:
            path = base_path / "merged"
        else:
            path = base_path
        
        if path.exists():
            return path
        return None


# Global trainer instance
trainer = FineTuningTrainer()

"""
API routes for fine-tuning module.
"""
from fastapi import APIRouter, HTTPException, Query, Body
from fastapi.responses import JSONResponse, FileResponse
from typing import Dict, Any, Optional, List
import uuid
import os
import zipfile
from pathlib import Path
import tempfile
import shutil

from app.finetuning.models_registry import get_all_models, get_model
from app.finetuning.datasets_registry import get_all_datasets, get_dataset, get_datasets_for_model, load_dataset_data
from app.finetuning.training_config import get_hyperparams_for_model, format_hyperparams_for_display
from app.finetuning.trainer import trainer, FINETUNED_MODELS_DIR
from app.finetuning.progress_tracker import TrainingStatus
from app.utils import logger

finetuning_router = APIRouter(prefix="/finetune", tags=["finetuning"])


# ============= Models Endpoints =============

@finetuning_router.get("/models")
async def list_models():
    """List all available base models for fine-tuning with download status."""
    try:
        models = get_all_models()
        
        # Check download status for each model
        for model in models:
            cache_dir = FINETUNED_MODELS_DIR / "cache" / model["id"]
            config_file = cache_dir / "config.json"
            model["is_downloaded"] = config_file.exists()
            
            # Get download size if cached
            if model["is_downloaded"]:
                total_size = 0
                for dirpath, dirnames, filenames in os.walk(cache_dir):
                    for f in filenames:
                        fp = os.path.join(dirpath, f)
                        if os.path.exists(fp):
                            total_size += os.path.getsize(fp)
                model["cached_size_mb"] = round(total_size / (1024 * 1024), 1)
        
        return {"models": models, "total": len(models)}
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.get("/models/completed")
async def get_completed_models():
    """Get list of completed fine-tuned models."""
    try:
        models = trainer.get_completed_models()
        return {"models": models, "total": len(models)}
    except Exception as e:
        logger.error(f"Error getting completed models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.delete("/models/{job_id}")
async def delete_finetuned_model(job_id: str):
    """Delete a fine-tuned model and its files."""
    try:
        import shutil
        
        # Get model path
        model_path = trainer.get_model_download_path(job_id)
        if model_path is None:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Delete model directory
        if model_path.exists():
            shutil.rmtree(model_path)
            logger.info(f"Deleted fine-tuned model: {job_id}")
        
        return {"message": f"Model {job_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.get("/models/{model_id}")
async def get_model_info(model_id: str):
    """Get detailed information about a specific model."""
    try:
        model = get_model(model_id)
        return {"model": model}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.post("/models/{model_id}/download")
async def download_model_to_cache(model_id: str):
    """Download and cache a model locally."""
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification
        from app.finetuning.models_registry import get_model
        import time
        
        model_info = get_model(model_id)
        cache_dir = FINETUNED_MODELS_DIR / "cache" / model_id
        cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if already cached
        config_file = cache_dir / "config.json"
        if config_file.exists():
            return {
                "model_id": model_id,
                "status": "already_cached",
                "message": f"{model_info['name']} is already downloaded",
                "path": str(cache_dir)
            }
        
        logger.info(f"Downloading {model_info['name']}...")
        
        # Download tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        tokenizer.save_pretrained(str(cache_dir))
        
        # Download model
        if model_info["type"] == "text_generation":
            model = AutoModelForCausalLM.from_pretrained(model_id)
        else:
            model = AutoModelForSequenceClassification.from_pretrained(model_id)
        
        model.save_pretrained(str(cache_dir))
        
        # Save metadata
        metadata = {
            "model_id": model_id,
            "name": model_info["name"],
            "size_mb": model_info["size_mb"],
            "type": model_info["type"],
            "downloaded_at": time.time()
        }
        
        with open(cache_dir / "download_metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Model {model_info['name']} downloaded successfully")
        
        return {
            "model_id": model_id,
            "status": "downloaded",
            "message": f"{model_info['name']} downloaded successfully",
            "path": str(cache_dir)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error downloading model: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to download model: {str(e)}")


@finetuning_router.get("/models/{model_id}/datasets")
async def get_compatible_datasets(model_id: str):
    """Get datasets compatible with a specific model."""
    try:
        datasets = get_datasets_for_model(model_id)
        return {"datasets": datasets, "total": len(datasets)}
    except Exception as e:
        logger.error(f"Error getting compatible datasets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Datasets Endpoints =============

@finetuning_router.get("/datasets")
async def list_datasets():
    """List all available datasets for fine-tuning with download status."""
    try:
        datasets = get_all_datasets()
        
        # Check download status for each dataset
        for dataset in datasets:
            cache_file = FINETUNED_MODELS_DIR / "cache" / "datasets" / dataset["file"]
            dataset["is_downloaded"] = cache_file.exists()
            if dataset["is_downloaded"]:
                dataset["cached_size_bytes"] = cache_file.stat().st_size if cache_file.exists() else 0
        
        return {"datasets": datasets, "total": len(datasets)}
    except Exception as e:
        logger.error(f"Error listing datasets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.post("/datasets/{dataset_id}/download")
async def download_dataset(dataset_id: str):
    """Download and cache a dataset from HuggingFace - all splits."""
    try:
        import time
        from app.finetuning.datasets_registry import get_dataset, DATASETS_REGISTRY
        from datasets import load_dataset
        import json
        
        dataset_info = get_dataset(dataset_id)
        cache_dir = FINETUNED_MODELS_DIR / "cache" / "datasets"
        cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if already cached (any split exists)
        existing_files = list(cache_dir.glob(f"{dataset_id}_*.json"))
        if existing_files:
            return {
                "dataset_id": dataset_id,
                "status": "already_cached",
                "message": f"{dataset_info['name']} is already downloaded",
                "splits": [f.stem.replace(f"{dataset_id}_", "") for f in existing_files]
            }
        
        logger.info(f"Downloading {dataset_info['name']} from HuggingFace...")
        
        hf_id = dataset_info.get("huggingface_id", dataset_id)
        downloaded_splits = []
        
        try:
            if dataset_id == "mbpp":
                hf_dataset = load_dataset("mbpp")
                splits_data = {}
                for split_name in hf_dataset.keys():
                    split_data = hf_dataset[split_name]
                    splits_data[split_name] = [{"input": item["text"], "output": "\n".join(item["code"])} for item in split_data]
            elif dataset_id == "gsm8k":
                hf_dataset = load_dataset("gsm8k", "main")
                splits_data = {}
                for split_name in hf_dataset.keys():
                    split_data = hf_dataset[split_name]
                    splits_data[split_name] = [{"input": item["question"], "output": item["answer"]} for item in split_data]
            elif dataset_id == "roc_stories":
                hf_dataset = load_dataset("roc_stories", split="train")
                splits_data = {"train": [{"text": f"{item['sent1']} {item['sent2']} {item['sent3']} {item['sent4']} {item['sent5']}"} for item in hf_dataset]}
            elif dataset_id == "daily_dialog":
                hf_dataset = load_dataset("daily_dialog", split="train")
                data = []
                for item in hf_dataset:
                    dialog = item["dialog"]
                    for i in range(0, len(dialog)-1, 2):
                        data.append({"input": dialog[i], "output": dialog[i+1]})
                splits_data = {"train": data}
            elif dataset_id == "imdb_subset":
                hf_dataset = load_dataset("imdb")
                splits_data = {}
                for split_name in hf_dataset.keys():
                    split_data = hf_dataset[split_name]
                    splits_data[split_name] = [{"text": item["text"], "label": "positive" if item["label"] == 1 else "negative"} for item in split_data]
            elif dataset_id == "sciq":
                hf_dataset = load_dataset("sciq")
                splits_data = {}
                for split_name in hf_dataset.keys():
                    split_data = hf_dataset[split_name]
                    splits_data[split_name] = [{"input": item["question"], "output": item["correct_answer"]} for item in split_data]
            else:
                raise ValueError(f"Unknown dataset: {dataset_id}")
        except Exception as e:
            logger.error(f"Failed to download from HuggingFace: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to download dataset from HuggingFace: {str(e)}")
        
        # Save each split as separate file
        for split_name, data in splits_data.items():
            split_file = cache_dir / f"{dataset_id}_{split_name}.json"
            with open(split_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            downloaded_splits.append(split_name)
            logger.info(f"Saved {split_name} split: {len(data)} samples")
        
        # Save metadata
        metadata = {
            "dataset_id": dataset_id,
            "name": dataset_info["name"],
            "size": dataset_info["size"],
            "total_samples": sum(len(d) for d in splits_data.values()),
            "type": dataset_info["task_type"],
            "huggingface_id": hf_id,
            "splits": downloaded_splits,
            "split_counts": {split: len(data) for split, data in splits_data.items()},
            "downloaded_at": time.time()
        }
        
        with open(cache_dir / f"{dataset_id}_metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        total_samples = sum(len(d) for d in splits_data.values())
        logger.info(f"Dataset {dataset_info['name']} downloaded successfully ({total_samples} total samples across {len(downloaded_splits)} splits)")
        
        return {
            "dataset_id": dataset_id,
            "status": "downloaded",
            "message": f"{dataset_info['name']} downloaded successfully ({total_samples} samples, {len(downloaded_splits)} splits)",
            "splits": downloaded_splits,
            "split_counts": {split: len(splits_data[split]) for split in downloaded_splits}
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading dataset: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to download dataset: {str(e)}")


@finetuning_router.get("/datasets/{dataset_id}")
async def get_dataset_info(dataset_id: str):
    """Get detailed information about a specific dataset."""
    try:
        dataset = get_dataset(dataset_id)
        return {"dataset": dataset}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting dataset info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.get("/datasets/{dataset_id}/preview")
async def get_dataset_preview(dataset_id: str, split: str = Query("train"), limit: int = Query(50, ge=1, le=200)):
    """Get a preview of dataset samples. Auto-detects available splits."""
    try:
        import json
        
        dataset = get_dataset(dataset_id)
        cache_dir = FINETUNED_MODELS_DIR / "cache" / "datasets"
        
        # Auto-detect available splits (exclude metadata files)
        split_files = list(cache_dir.glob(f"{dataset_id}_*.json"))
        available_splits = [
            f.stem.replace(f"{dataset_id}_", "") 
            for f in split_files 
            if not f.stem.endswith("_metadata")
        ]
        
        # If no split files found, check metadata
        metadata_file = cache_dir / f"{dataset_id}_metadata.json"
        if metadata_file.exists() and not available_splits:
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            available_splits = metadata.get("splits", ["train"])
        
        # If still no splits, default to preview from registry
        if not available_splits:
            return {
                "dataset_id": dataset_id,
                "name": dataset["name"],
                "preview": dataset.get("preview", [])[:limit],
                "format_type": dataset["format_type"],
                "available_splits": available_splits,
                "current_split": split,
                "total_samples": dataset.get("samples", 0)
            }
        
        # Load the requested split (or first available if requested split doesn't exist)
        if split not in available_splits:
            split = available_splits[0]
        
        split_file = cache_dir / f"{dataset_id}_{split}.json"
        if split_file.exists():
            with open(split_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = []
        
        # Get sample count from metadata
        split_counts = {}
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            split_counts = metadata.get("split_counts", {})
        
        return {
            "dataset_id": dataset_id,
            "name": dataset["name"],
            "preview": data[:limit],
            "format_type": dataset["format_type"],
            "available_splits": available_splits,
            "current_split": split,
            "total_samples": len(data),
            "split_counts": split_counts
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting dataset preview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Training Configuration Endpoints =============

@finetuning_router.get("/config/{model_id}")
async def get_training_config(model_id: str):
    """Get training configuration for a model."""
    try:
        model = get_model(model_id)
        hyperparams = get_hyperparams_for_model(model["type"])
        formatted_params = format_hyperparams_for_display(hyperparams)
        
        return {
            "model_id": model_id,
            "model_name": model["name"],
            "task_type": model["type"],
            "hyperparameters": formatted_params,
            "raw_hyperparameters": hyperparams,
            "estimated_time_minutes": 3,
            "code_template": model.get("training_code_template", "")
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting training config: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Training Job Endpoints =============

@finetuning_router.post("/train")
async def start_training(
    model_id: str = Body(..., embed=True),
    dataset_id: str = Body(..., embed=True)
):
    """Start a fine-tuning job."""
    try:
        # Validate model and dataset exist
        model = get_model(model_id)
        dataset = get_dataset(dataset_id)
        
        # Check compatibility
        if model_id not in dataset["compatible_models"]:
            raise HTTPException(
                status_code=400,
                detail=f"Model {model_id} is not compatible with dataset {dataset_id}"
            )
        
        # Generate job ID
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        
        # Start training
        progress = await trainer.start_training(job_id, model_id, dataset_id)
        
        return {
            "job_id": job_id,
            "status": progress.status.value,
            "message": f"Training started for {model['name']} with {dataset['name']}",
            "estimated_time_minutes": 3
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.get("/jobs")
async def list_training_jobs():
    """List all training jobs."""
    try:
        jobs = trainer.get_completed_models()
        return {"jobs": jobs, "total": len(jobs)}
    except Exception as e:
        logger.error(f"Error listing training jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.get("/jobs/{job_id}")
async def get_training_progress(job_id: str):
    """Get progress of a specific training job."""
    try:
        progress = trainer.get_training_progress(job_id)
        if progress is None:
            # Check if it's a completed job
            completed_jobs = trainer.get_completed_models()
            job = next((j for j in completed_jobs if j["job_id"] == job_id), None)
            if job:
                return {
                    "job_id": job_id,
                    "status": "completed",
                    "model_id": job["model_id"],
                    "dataset_id": job["dataset_id"],
                    "training_time": job["training_time"],
                    "final_loss": job["final_loss"],
                    "created_at": job["created_at"]
                }
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        return progress
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting training progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@finetuning_router.post("/jobs/{job_id}/cancel")
async def cancel_training(job_id: str):
    """Cancel a training job."""
    try:
        success = trainer.cancel_training(job_id)
        if success:
            return {"message": f"Training job {job_id} cancelled"}
        else:
            raise HTTPException(status_code=400, detail="Cannot cancel job (already completed or not found)")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Model Download Endpoints =============

@finetuning_router.get("/download/{job_id}")
async def download_model(job_id: str, merged: bool = Query(False)):
    """Download a fine-tuned model as ZIP file."""
    try:
        model_path = trainer.get_model_download_path(job_id, merged=merged)
        if model_path is None:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Create ZIP file
        zip_filename = f"finetuned_{job_id}.zip"
        zip_path = FINETUNED_MODELS_DIR / zip_filename
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(model_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, model_path)
                    zipf.write(file_path, arcname)
        
        return FileResponse(
            path=str(zip_path),
            filename=zip_filename,
            media_type="application/zip"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading model: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup ZIP file after sending
        if 'zip_path' in locals() and zip_path.exists():
            try:
                zip_path.unlink()
            except:
                pass


# ============= Model Testing Endpoints =============

@finetuning_router.post("/test/{job_id}")
async def test_model(
    job_id: str,
    input_text: str = Body(..., embed=True),
    max_length: int = Body(100)
):
    """Test a fine-tuned model with sample input."""
    try:
        from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification
        
        model_path = trainer.get_model_download_path(job_id, merged=True)
        if model_path is None:
            # Try unmerged
            model_path = trainer.get_model_download_path(job_id, merged=False)
        
        if model_path is None:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Load model and tokenizer
        tokenizer = AutoTokenizer.from_pretrained(str(model_path))
        
        # Try to determine task type from metadata
        metadata_file = model_path / "training_metadata.json"
        if metadata_file.exists():
            import json
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            model_id = metadata.get("model_id", "")
            # Determine if it's classification or generation
            if "distilbert" in model_id.lower():
                model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
                # For classification, return predicted label
                inputs = tokenizer(input_text, return_tensors="pt", truncation=True, padding=True)
                outputs = model(**inputs)
                predicted_class = outputs.logits.argmax(-1).item()
                return {
                    "job_id": job_id,
                    "input": input_text,
                    "prediction": f"Class: {predicted_class}",
                    "type": "classification"
                }
            else:
                model = AutoModelForCausalLM.from_pretrained(str(model_path))
                # For generation, return generated text
                inputs = tokenizer(input_text, return_tensors="pt")
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    num_return_sequences=1,
                    do_sample=True,
                    temperature=0.8
                )
                generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
                return {
                    "job_id": job_id,
                    "input": input_text,
                    "generated_text": generated_text,
                    "type": "generation"
                }
        else:
            raise HTTPException(status_code=400, detail="Unable to determine model type")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error testing model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Chat Endpoint for Fine-tuned Models =============

@finetuning_router.post("/chat/{job_id}")
async def chat_with_model(
    job_id: str,
    message: str = Body(..., embed=True),
    max_length: int = Body(200),
    conversation_history: Optional[List[Dict[str, str]]] = Body(None)
):
    """Chat with a fine-tuned model."""
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification
        
        model_path = trainer.get_model_download_path(job_id, merged=True)
        if model_path is None:
            model_path = trainer.get_model_download_path(job_id, merged=False)
        
        if model_path is None:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Load model and tokenizer
        tokenizer = AutoTokenizer.from_pretrained(str(model_path))
        
        # Try to determine task type from metadata
        metadata_file = model_path / "training_metadata.json"
        if metadata_file.exists():
            import json
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            model_id = metadata.get("model_id", "")
            
            # Determine if it's classification or generation
            if "distilbert" in model_id.lower():
                model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
                inputs = tokenizer(message, return_tensors="pt", truncation=True, padding=True)
                outputs = model(**inputs)
                predicted_class = outputs.logits.argmax(-1).item()
                
                # Get label mapping if available
                labels = metadata.get("labels", {0: "negative", 1: "positive"})
                label = labels.get(str(predicted_class), f"Class {predicted_class}")
                
                return {
                    "job_id": job_id,
                    "message": message,
                    "response": f"I classify this as: {label}",
                    "type": "classification",
                    "confidence": float(outputs.logits.softmax(-1)[0][predicted_class])
                }
            else:
                model = AutoModelForCausalLM.from_pretrained(str(model_path))
                
                # Build prompt with conversation history if available
                if conversation_history and len(conversation_history) > 0:
                    prompt = ""
                    for msg in conversation_history[-5:]:  # Last 5 messages
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        if role == "user":
                            prompt += f"### Input: {content}\n"
                        else:
                            prompt += f"### Output: {content}\n"
                    prompt += f"### Input: {message}\n### Output:"
                else:
                    prompt = f"### Input: {message}\n### Output:"
                
                # Generate response
                inputs = tokenizer(prompt, return_tensors="pt")
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    num_return_sequences=1,
                    do_sample=True,
                    temperature=0.8,
                    top_p=0.95,
                    pad_token_id=tokenizer.eos_token_id
                )
                
                # Extract only the generated part
                generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
                
                # Remove the prompt from the generated text
                if generated_text.startswith(prompt):
                    generated_text = generated_text[len(prompt):].strip()
                
                return {
                    "job_id": job_id,
                    "message": message,
                    "response": generated_text,
                    "type": "generation"
                }
        else:
            raise HTTPException(status_code=400, detail="Unable to determine model type")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error chatting with model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

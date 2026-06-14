"""
Model registry for fine-tuning.
Defines available models with metadata and configurations.
"""
from typing import Dict, List, Any

MODELS_REGISTRY: Dict[str, Dict[str, Any]] = {
    "distilgpt2": {
        "id": "distilgpt2",
        "name": "DistilGPT-2",
        "description": "Compact version of GPT-2 for text generation tasks",
        "size_mb": 85,
        "type": "text_generation",
        "base_model_id": "distilgpt2",
        "download_url": "https://huggingface.co/distilbert/distilgpt2",
        "capabilities": ["Creative Writing", "Code Generation", "Dialogue", "Story Generation"],
        "why_choose": "Perfect for creative writing, code generation, and conversational AI. Fast training (~3 mins) and excellent text quality.",
        "recommended_datasets": ["poetry_generation", "code_generation", "story_continuation", "dialogue_generation"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["c_attn", "c_proj"]
        },
        "training_code_template": """from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments
from peft import LoraConfig, get_peft_model, TaskType
import torch

# Load model and tokenizer
model_name = "distilgpt2"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Apply LoRA
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["c_attn", "c_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# Training arguments
training_args = TrainingArguments(
    output_dir="./finetuned_model",
    num_train_epochs=3,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=2e-5,
    weight_decay=0.01,
    logging_steps=10,
    save_steps=50,
    evaluation_strategy="no",
    fp16=torch.cuda.is_available(),
    report_to="none"
)

# Create trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    tokenizer=tokenizer
)

# Train
trainer.train()

# Save model
model.save_pretrained("./finetuned_model")
tokenizer.save_pretrained("./finetuned_model")
"""
    },
    "distilbert-base-uncased": {
        "id": "distilbert-base-uncased",
        "name": "DistilBERT",
        "description": "Compact BERT model for text classification tasks",
        "size_mb": 66,
        "type": "text_classification",
        "base_model_id": "distilbert-base-uncased",
        "download_url": "https://huggingface.co/distilbert/distilbert-base-uncased",
        "capabilities": ["Sentiment Analysis", "Spam Detection", "Intent Classification", "Topic Classification"],
        "why_choose": "Excellent for classification tasks. Lightweight, fast training (~2 mins), and state-of-the-art results.",
        "recommended_datasets": ["sentiment_analysis"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["q_lin", "v_lin"]
        },
        "training_code_template": """from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from peft import LoraConfig, get_peft_model, TaskType
import torch

# Load model and tokenizer
model_name = "distilbert-base-uncased"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)

# Apply LoRA
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_lin", "v_lin"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.SEQ_CLS
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# Training arguments
training_args = TrainingArguments(
    output_dir="./finetuned_model",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    gradient_accumulation_steps=2,
    learning_rate=2e-5,
    weight_decay=0.01,
    logging_steps=10,
    save_steps=50,
    evaluation_strategy="no",
    fp16=torch.cuda.is_available(),
    report_to="none"
)

# Create trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    tokenizer=tokenizer
)

# Train
trainer.train()

# Save model
model.save_pretrained("./finetuned_model")
tokenizer.save_pretrained("./finetuned_model")
"""
    },
    "gpt2": {
        "id": "gpt2",
        "name": "GPT-2 Small",
        "description": "Original GPT-2 model (117M parameters)",
        "size_mb": 548,
        "type": "text_generation",
        "base_model_id": "gpt2",
        "download_url": "https://huggingface.co/openai-community/gpt2",
        "capabilities": ["Creative Writing", "Code Generation", "Article Writing", "Story Generation"],
        "why_choose": "More powerful than DistilGPT-2 with better text quality. Slightly larger but still fast training (~4 mins).",
        "recommended_datasets": ["poetry_generation", "code_generation", "story_continuation"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["c_attn", "c_proj"]
        },
        "training_code_template": """# Same as DistilGPT-2 but with model_name = "gpt2"
"""
    },
    "bert-base-uncased": {
        "id": "bert-base-uncased",
        "name": "BERT Base",
        "description": "Original BERT model for classification (110M parameters)",
        "size_mb": 440,
        "type": "text_classification",
        "base_model_id": "bert-base-uncased",
        "download_url": "https://huggingface.co/google-bert/bert-base-uncased",
        "capabilities": ["Sentiment Analysis", "Spam Detection", "Topic Classification", "NER"],
        "why_choose": "More accurate than DistilBERT for complex classification tasks. Training takes ~4 mins.",
        "recommended_datasets": ["sentiment_analysis", "intent_detection"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["query", "value"]
        },
        "training_code_template": """# Same as DistilBERT but with model_name = "bert-base-uncased"
"""
    },
    "microsoft/phi-2": {
        "id": "microsoft/phi-2",
        "name": "Phi-2 (Quantized)",
        "description": "Microsoft's Phi-2 - small but powerful reasoning model",
        "size_mb": 280,
        "type": "text_generation",
        "base_model_id": "microsoft/phi-2",
        "download_url": "https://huggingface.co/microsoft/phi-2",
        "capabilities": ["Reasoning", "Code Generation", "QA", "Math"],
        "why_choose": "Excellent reasoning capabilities. Better than GPT-2 for logical tasks. Training ~5 mins.",
        "recommended_datasets": ["code_generation", "math_problems"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["q_proj", "v_proj"]
        },
        "training_code_template": """# Same format but with model_name = "microsoft/phi-2"
"""
    },
    "google/mobilebert-uncased": {
        "id": "google/mobilebert-uncased",
        "name": "MobileBERT",
        "description": "Ultra-compact BERT for mobile/edge devices",
        "size_mb": 100,
        "type": "text_classification",
        "base_model_id": "google/mobilebert-uncased",
        "download_url": "https://huggingface.co/google/mobilebert-uncased",
        "capabilities": ["Sentiment Analysis", "Intent Detection", "Spam Detection"],
        "why_choose": "Smallest classification model. Perfect for deployment on edge devices. Training ~2 mins.",
        "recommended_datasets": ["sentiment_analysis", "intent_detection"],
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.05,
            "target_modules": ["query", "value"]
        },
        "training_code_template": """# Same as BERT but with model_name = "google/mobilebert-uncased"
"""
    }
}


def get_all_models() -> List[Dict[str, Any]]:
    """Get all available models."""
    return list(MODELS_REGISTRY.values())


def get_model(model_id: str) -> Dict[str, Any]:
    """Get a specific model by ID."""
    if model_id not in MODELS_REGISTRY:
        raise ValueError(f"Model '{model_id}' not found")
    return MODELS_REGISTRY[model_id]


def get_model_download_info(model_id: str) -> Dict[str, Any]:
    """Get model information needed for download."""
    model = get_model(model_id)
    return {
        "id": model["id"],
        "name": model["name"],
        "size_mb": model["size_mb"],
        "base_model_id": model["base_model_id"]
    }

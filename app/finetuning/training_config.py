"""
Training configuration with fixed hyperparameters.
"""
from typing import Dict, Any

# Fixed hyperparameters for text generation models (GPT-2 family)
TEXT_GENERATION_HYPERPARAMS: Dict[str, Any] = {
    "num_train_epochs": 3,
    "per_device_train_batch_size": 4,
    "gradient_accumulation_steps": 4,
    "learning_rate": 2e-5,
    "weight_decay": 0.01,
    "warmup_ratio": 0.1,
    "lora_r": 16,
    "lora_alpha": 32,
    "lora_dropout": 0.05,
    "max_length": 128,
    "fp16": False,  # Will be auto-detected based on hardware
    "logging_steps": 10,
    "save_steps": 50,
    "seed": 42
}

# Fixed hyperparameters for classification models (BERT family)
TEXT_CLASSIFICATION_HYPERPARAMS: Dict[str, Any] = {
    "num_train_epochs": 3,
    "per_device_train_batch_size": 8,
    "gradient_accumulation_steps": 2,
    "learning_rate": 2e-5,
    "weight_decay": 0.01,
    "warmup_ratio": 0.1,
    "lora_r": 16,
    "lora_alpha": 32,
    "lora_dropout": 0.05,
    "max_length": 128,
    "fp16": False,  # Will be auto-detected based on hardware
    "logging_steps": 10,
    "save_steps": 50,
    "seed": 42
}


def get_hyperparams_for_model(model_type: str) -> Dict[str, Any]:
    """Get hyperparameters based on model type."""
    if model_type == "text_generation":
        return TEXT_GENERATION_HYPERPARAMS
    elif model_type == "text_classification":
        return TEXT_CLASSIFICATION_HYPERPARAMS
    else:
        raise ValueError(f"Unknown model type: {model_type}")


def format_hyperparams_for_display(hyperparams: Dict[str, Any]) -> Dict[str, str]:
    """Format hyperparameters for UI display."""
    return {
        "Learning Rate": str(hyperparams["learning_rate"]),
        "Epochs": str(hyperparams["num_train_epochs"]),
        "Batch Size": str(hyperparams["per_device_train_batch_size"]),
        "Gradient Accumulation": str(hyperparams["gradient_accumulation_steps"]),
        "LoRA Rank (r)": str(hyperparams["lora_r"]),
        "LoRA Alpha": str(hyperparams["lora_alpha"]),
        "LoRA Dropout": str(hyperparams["lora_dropout"]),
        "Max Sequence Length": str(hyperparams["max_length"]),
        "Weight Decay": str(hyperparams["weight_decay"]),
        "Warmup Ratio": str(hyperparams["warmup_ratio"]),
        "Random Seed": str(hyperparams["seed"])
    }

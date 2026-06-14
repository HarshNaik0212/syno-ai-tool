"""
Dataset registry for fine-tuning.
Defines available datasets with metadata and previews.
"""
from typing import Dict, List, Any
import json
import os

DATASETS_REGISTRY: Dict[str, Dict[str, Any]] = {
    "mbpp": {
        "id": "mbpp",
        "name": "MBPP (Python Programming)",
        "description": "Most Basic Python Programming problems with solutions",
        "size": "5 MB",
        "size_bytes": 5242880,
        "samples": 974,
        "task_type": "text_generation",
        "compatible_models": ["distilgpt2", "gpt2", "microsoft/phi-2"],
        "why_this_model": "Perfect for teaching code generation. Clean Python problems with verified solutions.",
        "preview_limit": 5,
        "file": "mbpp.json",
        "format_type": "input_output",
        "is_downloaded": False,
        "huggingface_id": "mbpp",
        "has_splits": True,
        "preview": [
            {"input": "Write a function to find the maximum of three numbers", "output": "def max_of_three(a, b, c):\n    return max(a, b, c)"},
            {"input": "Create a function to check if a string is palindrome", "output": "def is_palindrome(s):\n    return s == s[::-1]"}
        ]
    },
    "gsm8k": {
        "id": "gsm8k",
        "name": "GSM8K (Math Reasoning)",
        "description": "Grade school math word problems with step-by-step solutions",
        "size": "3 MB",
        "size_bytes": 3145728,
        "samples": 8500,
        "task_type": "text_generation",
        "compatible_models": ["distilgpt2", "gpt2", "microsoft/phi-2"],
        "why_this_model": "Best dataset for teaching mathematical reasoning and step-by-step problem solving.",
        "preview_limit": 5,
        "file": "gsm8k.json",
        "format_type": "input_output",
        "is_downloaded": False,
        "huggingface_id": "gsm8k",
        "has_splits": True,
        "preview": [
            {"input": "Janet has 15 apples. She gives 3 to her friend. How many apples does she have left?", "output": "Step 1: Start with 15 apples\nStep 2: Subtract 3 apples\n15 - 3 = 12\nAnswer: 12 apples"},
            {"input": "A train travels 60 miles per hour. How far will it travel in 2.5 hours?", "output": "Step 1: Speed = 60 mph\nStep 2: Time = 2.5 hours\nStep 3: Distance = Speed × Time\n60 × 2.5 = 150\nAnswer: 150 miles"}
        ]
    },
    "roc_stories": {
        "id": "roc_stories",
        "name": "ROCStories (Creative Writing)",
        "description": "50,000 short 5-sentence stories for creative writing",
        "size": "5 MB",
        "size_bytes": 5242880,
        "samples": 50000,
        "task_type": "text_generation",
        "compatible_models": ["distilgpt2", "gpt2", "microsoft/phi-2"],
        "why_this_model": "Perfect for teaching narrative structure, character development, and creative storytelling.",
        "preview_limit": 5,
        "file": "roc_stories.json",
        "format_type": "text_only",
        "is_downloaded": False,
        "huggingface_id": "roc_stories",
        "preview": [
            {"text": "Sarah woke up early on Saturday morning. She made herself a cup of coffee and sat by the window. The sun was just rising, painting the sky in pink and orange. She smiled, enjoying the quiet moment before the day began."},
            {"text": "Tom found an old map in his grandfather's attic. It showed a trail through the forest behind his house. He decided to follow it the next day. The trail led to a beautiful hidden lake he never knew existed."}
        ]
    },
    "daily_dialog": {
        "id": "daily_dialog",
        "name": "DailyDialog (Conversation)",
        "description": "13,000 real daily life conversations for dialogue training",
        "size": "15 MB",
        "size_bytes": 15728640,
        "samples": 13000,
        "task_type": "text_generation",
        "compatible_models": ["distilgpt2", "gpt2", "microsoft/phi-2"],
        "why_this_model": "Real everyday conversations teach natural dialogue patterns and conversational flow.",
        "preview_limit": 5,
        "file": "daily_dialog.json",
        "format_type": "input_output",
        "is_downloaded": False,
        "huggingface_id": "daily_dialog",
        "preview": [
            {"input": "Hi, how are you doing today?", "output": "I'm doing great, thanks for asking! How about you?"},
            {"input": "Could you recommend a good restaurant nearby?", "output": "Sure! There's a nice Italian place on Main Street. Would you like me to give you directions?"}
        ]
    },
    "imdb_subset": {
        "id": "imdb_subset",
        "name": "IMDB Reviews (Sentiment)",
        "description": "5,000 movie reviews for sentiment classification",
        "size": "40 MB",
        "size_bytes": 41943040,
        "samples": 5000,
        "task_type": "text_classification",
        "compatible_models": ["distilbert-base-uncased", "bert-base-uncased", "google/mobilebert-uncased"],
        "why_this_model": "Classic sentiment analysis dataset. Teaches models to detect positive vs negative opinions.",
        "preview_limit": 5,
        "file": "imdb_subset.json",
        "format_type": "text_label",
        "is_downloaded": False,
        "huggingface_id": "imdb",
        "has_splits": True,
        "preview": [
            {"text": "This movie was absolutely incredible! The acting was superb and the story kept me engaged till the end.", "label": "positive"},
            {"text": "Terrible waste of time. The plot made no sense and the acting was horrible.", "label": "negative"}
        ]
    },
    "sciq": {
        "id": "sciq",
        "name": "SciQ (Science Knowledge)",
        "description": "13,000 science questions covering biology, chemistry, physics",
        "size": "3 MB",
        "size_bytes": 3145728,
        "samples": 13000,
        "task_type": "text_generation",
        "compatible_models": ["distilgpt2", "gpt2", "microsoft/phi-2"],
        "why_this_model": "Broad science knowledge helps model answer factual questions and explain scientific concepts.",
        "preview_limit": 5,
        "file": "sciq.json",
        "format_type": "input_output",
        "is_downloaded": False,
        "huggingface_id": "sciq",
        "preview": [
            {"input": "What is the powerhouse of the cell?", "output": "The mitochondria is the powerhouse of the cell. It produces energy through cellular respiration."},
            {"input": "What gas do plants absorb from the atmosphere?", "output": "Plants absorb carbon dioxide (CO2) from the atmosphere during photosynthesis."}
        ]
    }
}


def get_all_datasets() -> List[Dict[str, Any]]:
    """Get all available datasets."""
    return list(DATASETS_REGISTRY.values())


def get_dataset(dataset_id: str) -> Dict[str, Any]:
    """Get a specific dataset by ID."""
    if dataset_id not in DATASETS_REGISTRY:
        raise ValueError(f"Dataset '{dataset_id}' not found")
    return DATASETS_REGISTRY[dataset_id]


def get_datasets_for_model(model_id: str) -> List[Dict[str, Any]]:
    """Get all datasets compatible with a specific model."""
    return [
        ds for ds in DATASETS_REGISTRY.values()
        if model_id in ds["compatible_models"]
    ]


def load_dataset_data(dataset_id: str) -> List[Dict[str, Any]]:
    """Load the actual dataset from file or HuggingFace."""
    import json
    from pathlib import Path
    
    # Check if cached
    cache_dir = Path(__file__).parent.parent.parent / "storage" / "finetuned_models" / "cache" / "datasets"
    cache_file = cache_dir / f"{dataset_id}.json"
    
    if cache_file.exists():
        with open(cache_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    # Return preview data if not downloaded
    dataset_info = get_dataset(dataset_id)
    return dataset_info.get("preview", [])

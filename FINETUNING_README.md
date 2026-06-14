# Fine-Tuning Module Documentation

## Overview
The fine-tuning module allows users to fine-tune small LLM models (DistilGPT-2, DistilBERT) with pre-curated datasets using LoRA (Low-Rank Adaptation) for efficient training on CPU in under 5 minutes.

## Features
✅ **Model Selection**: Choose from lightweight models optimized for CPU training
✅ **Dataset Library**: 5 pre-curated datasets for various tasks
✅ **Smart Recommendations**: AI-powered dataset recommendations for each model
✅ **Dataset Preview**: View sample data before training
✅ **Transparent Configuration**: View all hyperparameters and training code
✅ **Real-time Progress**: Live updates during training
✅ **Model Playground**: Test your fine-tuned model before downloading
✅ **Easy Download**: Download as merged model (~100MB) or LoRA adapters only (~10MB)

## Architecture

### Backend Structure
```
app/finetuning/
├── __init__.py
├── datasets/                     # Dataset files
│   ├── poetry_corpus.json
│   ├── code_snippets.json
│   ├── sentiment_reviews.json
│   ├── story_openings.json
│   └── dialogue_pairs.json
├── datasets_registry.py          # Dataset metadata and loading
├── models_registry.py            # Model metadata and configurations
├── training_config.py            # Fixed hyperparameters
├── progress_tracker.py           # Training progress management
├── trainer.py                    # Main fine-tuning logic with LoRA
```

### Frontend Structure
```
frontend/src/components/finetuning/
├── ModelSelection.tsx            # Model selection component
├── DatasetSelection.tsx          # Dataset selection with preview
├── HyperparametersDisplay.tsx    # Configuration review
├── TrainingProgressDisplay.tsx   # Real-time progress tracking
├── ModelPlayground.tsx           # Model testing interface
├── FineTuningPage.tsx            # Main workflow orchestrator
└── index.ts                      # Barrel exports
```

## Available Models

### 1. DistilGPT-2 (85 MB)
- **Type**: Text Generation
- **Best For**: Creative writing, code generation, dialogue, story generation
- **Capabilities**: 
  - Creative Writing
  - Code Generation
  - Dialogue
  - Story Generation
- **Why Choose**: Perfect for creative writing, code generation, and conversational AI. Fast training (~3 mins) and excellent text quality.

### 2. DistilBERT (66 MB)
- **Type**: Text Classification
- **Best For**: Sentiment analysis, spam detection, intent classification
- **Capabilities**:
  - Sentiment Analysis
  - Spam Detection
  - Intent Classification
  - Topic Classification
- **Why Choose**: Excellent for classification tasks. Lightweight, fast training (~2 mins), and state-of-the-art results.

## Available Datasets

### 1. Poetry Generation
- **Compatible Models**: DistilGPT-2
- **Samples**: 20 classic poems
- **Format**: Text only
- **Why**: Teaches rhythm, rhyme, and metaphorical language

### 2. Code Snippets
- **Compatible Models**: DistilGPT-2
- **Samples**: 10 Python functions
- **Format**: Input/Output pairs
- **Why**: Trains model to generate correct Python code from descriptions

### 3. Sentiment Analysis
- **Compatible Models**: DistilBERT
- **Samples**: 20 movie reviews
- **Format**: Text with labels (positive/negative)
- **Why**: Essential for review analysis and customer feedback

### 4. Story Openings
- **Compatible Models**: DistilGPT-2
- **Samples**: 15 creative story beginnings
- **Format**: Text only
- **Why**: Teaches narrative structure and tension building

### 5. Dialogue Pairs
- **Compatible Models**: DistilGPT-2
- **Samples**: 10 customer service Q&A pairs
- **Format**: Input/Output pairs
- **Why**: Trains conversational AI patterns

## Training Configuration

### Fixed Hyperparameters (Optimized for CPU)

**Text Generation (GPT-2)**:
- Learning Rate: 2e-5
- Epochs: 3
- Batch Size: 4
- Gradient Accumulation: 4
- LoRA Rank (r): 16
- LoRA Alpha: 32
- LoRA Dropout: 0.05
- Max Sequence Length: 128
- Weight Decay: 0.01
- Warmup Ratio: 0.1

**Text Classification (BERT)**:
- Learning Rate: 2e-5
- Epochs: 3
- Batch Size: 8
- Gradient Accumulation: 2
- LoRA Rank (r): 16
- LoRA Alpha: 32
- LoRA Dropout: 0.05
- Max Sequence Length: 128
- Weight Decay: 0.01
- Warmup Ratio: 0.1

## LoRA (Low-Rank Adaptation)

### What is LoRA?
LoRA freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture. This dramatically reduces the number of trainable parameters.

### Benefits
- **10-100x fewer trainable parameters**
- **Faster training** (3-5 minutes on CPU)
- **Smaller output size** (adapter only ~10MB)
- **No catastrophic forgetting** (base model preserved)
- **Easy merging** for deployment

### Target Modules
- **GPT-2**: `c_attn`, `c_proj` (attention layers)
- **BERT**: `q_lin`, `v_lin` (query/value projections)

## API Endpoints

### Models
```
GET    /api/v1/finetune/models                      # List all models
GET    /api/v1/finetune/models/{model_id}            # Get model details
GET    /api/v1/finetune/models/{model_id}/datasets   # Get compatible datasets
```

### Datasets
```
GET    /api/v1/finetune/datasets                      # List all datasets
GET    /api/v1/finetune/datasets/{dataset_id}         # Get dataset info
GET    /api/v1/finetune/datasets/{dataset_id}/preview # Get dataset preview
```

### Training Configuration
```
GET    /api/v1/finetune/config/{model_id}             # Get training config
```

### Training Jobs
```
POST   /api/v1/finetune/train                         # Start training
GET    /api/v1/finetune/jobs                           # List all jobs
GET    /api/v1/finetune/jobs/{job_id}                  # Get job progress
POST   /api/v1/finetune/jobs/{job_id}/cancel           # Cancel job
```

### Model Download & Testing
```
GET    /api/v1/finetune/models/completed               # List completed models
GET    /api/v1/finetune/download/{job_id}              # Download model
POST   /api/v1/finetune/test/{job_id}                  # Test model
```

## Workflow

### Step 1: Select Model
- User sees available models (DistilGPT-2, DistilBERT)
- Each model shows capabilities, size, and why to choose it
- User clicks to select their preferred model

### Step 2: Select Dataset
- Shows only datasets compatible with selected model
- Each dataset displays:
  - Description and sample count
  - "Why this dataset?" explanation
  - Preview button to view sample data
- User can preview up to 5 samples before committing

### Step 3: Review Configuration
- Shows fixed hyperparameters with explanations
- Displays actual training code that will run
- Shows step-by-step training process
- User clicks "Start Fine-Tuning"

### Step 4: Training
- Real-time progress updates (polled every 2 seconds)
- Shows:
  - Overall progress percentage
  - Current step
  - Training loss
  - Epoch progress
  - ETA
  - Training logs
- User can cancel at any time

### Step 5: Playground
- Test the fine-tuned model interactively
- For generation models: Enter prompts, see generated text
- For classification models: Enter text, see predicted labels
- Download options:
  - **Merged Model** (~100MB): Complete, ready-to-use model
  - **LoRA Adapters Only** (~10MB): Lightweight, requires base model

## Installation

### Backend Dependencies
```bash
pip install transformers peft datasets accelerate sentencepiece protobuf
```

Or update your requirements:
```bash
pip install -r requirements.txt
```

### Frontend
No additional dependencies needed - all dependencies already in package.json

## Usage

### Starting the Server
```bash
# Backend
python -m app.main

# Frontend (in another terminal)
cd frontend
npm run dev
```

### Accessing the Feature
1. Open frontend at `http://localhost:5173`
2. Click "Fine-Tune" in the sidebar
3. Follow the 5-step workflow

## Storage

Fine-tuned models are stored in:
```
storage/finetuned_models/
├── {job_id}/
│   ├── adapter_model.safetensors    # LoRA adapters
│   ├── adapter_config.json
│   ├── pytorch_model.bin            # Full model
│   ├── tokenizer.json
│   ├── tokenizer_config.json
│   ├── training_metadata.json
│   └── merged/                      # Merged model (optional)
│       ├── pytorch_model.bin
│       ├── tokenizer.json
│       └── training_metadata.json
```

## Performance

### Training Time (CPU)
- **DistilGPT-2**: ~3 minutes
- **DistilBERT**: ~2 minutes

### Memory Usage
- **Peak RAM**: ~2-3 GB
- **Model Size**: 66-85 MB (base)
- **Output Size**: 
  - LoRA adapters: ~10 MB
  - Merged model: ~100 MB

## Troubleshooting

### Model Download Fails
- Check internet connection (models download from HuggingFace)
- Ensure HuggingFace is accessible
- Try again (automatic retry on failure)

### Training is Slow
- CPU training is expected to take 2-5 minutes
- Close other applications to free RAM
- Consider using smaller batch sizes (requires code modification)

### Out of Memory
- Reduce batch size in `training_config.py`
- Close other applications
- Ensure at least 4GB free RAM

### Test Model Fails
- Ensure training completed successfully
- Check that merged model exists
- Verify model files are not corrupted

## Future Enhancements

### Planned Features
- [ ] Custom dataset uploads
- [ ] Hyperparameter tuning UI
- [ ] Model comparison tools
- [ ] Training metrics visualization
- [ ] Export to ONNX/GGUF formats
- [ ] GPU support for faster training
- [ ] More models (TinyLlama, Phi-2, MobileBERT)
- [ ] More datasets (custom JSON/CSV upload)
- [ ] Training history and analytics dashboard

### Advanced Features
- [ ] QLoRA (4-bit quantization) for even smaller models
- [ ] Prompt tuning / P-tuning
- [ ] Multi-task fine-tuning
- [ ] Model evaluation benchmarks
- [ ] One-click deployment to HuggingFace

## Technical Details

### Why These Models?

**DistilGPT-2**:
- 6x smaller than GPT-2 (85MB vs 548MB)
- 2x faster inference
- Retains 97% of GPT-2's performance
- Perfect for edge deployment

**DistilBERT**:
- 40% smaller than BERT-base
- 60% faster inference
- Retains 97% of BERT's performance
- State-of-the-art for classification

### Why LoRA?

1. **Efficiency**: Only 0.01-0.1% of parameters trained
2. **Speed**: 3-5 minutes vs hours for full fine-tuning
3. **Storage**: Adapters are ~10MB vs 100MB+ for full models
4. **Flexibility**: Multiple adapters can share one base model
5. **Quality**: Comparable performance to full fine-tuning

### Dataset Design

All datasets are:
- **Small**: Under 5KB for fast loading
- **Curated**: High-quality, representative samples
- **Balanced**: Even distribution across classes/tasks
- **Real-world**: Practical use cases, not synthetic

## License

This module is part of the Syno AI project. All models and datasets are from public sources:
- **DistilGPT-2**: HuggingFace (Apache 2.0)
- **DistilBERT**: HuggingFace (Apache 2.0)
- **Datasets**: Public domain / Creative Commons

## Support

For issues or questions:
1. Check this documentation
2. Review error logs in browser console and backend terminal
3. Verify all dependencies are installed
4. Ensure adequate system resources (RAM, storage)

---

**Built with ❤️ using HuggingFace Transformers, PEFT, and React**

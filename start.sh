#!/bin/bash
# Syno AI Startup Script

echo "🚀 Starting Syno AI..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create one with your Groq API key."
    exit 1
fi

# Create necessary directories
mkdir -p storage logs

# Install dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the server
echo "🌐 Starting FastAPI server on http://0.0.0.0:8000"
echo "📚 API Docs: http://0.0.0.0:8000/docs"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

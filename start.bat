@echo off
REM Syno AI Startup Script for Windows

echo.
echo ====================================
echo    Syno AI - Starting Server
echo ====================================
echo.

REM Check if .env exists
if not exist .env (
    echo [ERROR] .env file not found!
    echo Please create .env with your Groq API key.
    pause
    exit /b 1
)

REM Create necessary directories
if not exist storage mkdir storage
if not exist logs mkdir logs

REM Check if dependencies are installed
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo [INFO] Installing dependencies...
    pip install -r requirements.txt
)

REM Start the server
echo.
echo [INFO] Starting FastAPI server...
echo [INFO] API Docs: http://localhost:8000/docs
echo [INFO] Health Check: http://localhost:8000/health
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause

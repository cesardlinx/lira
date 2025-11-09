@echo off
REM LIRA API Start Script for Windows

echo Starting LIRA API...

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Creating...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
if not exist "venv\installed" (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo. > venv\installed
)

REM Check if .env exists
if not exist ".env" (
    echo Error: .env file not found!
    echo Please copy .env.example to .env and add your API keys
    exit /b 1
)

REM Start the server
echo Starting FastAPI server...
uvicorn main:app --reload --host 0.0.0.0 --port 8000


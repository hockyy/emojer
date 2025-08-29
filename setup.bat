@echo off
echo Installing Emojer dependencies...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH!
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo Installing required packages...
pip install --upgrade pip
pip install -r requirements.txt

REM Download pretrained sentiment model on first run
echo.
echo Downloading pretrained sentiment analysis model...
echo This may take a few minutes on first run...
python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')"

echo.
echo Setup complete! You can now run emojer.bat to start the application.
pause

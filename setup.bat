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

REM Download pretrained models and setup data
echo.
echo Setting up AI models...
echo This may take several minutes on first run...
echo.
echo 1. Downloading semantic similarity model (SentenceTransformer)...
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
echo.
echo 2. Setting up spell checker dictionary...
python -c "from spellchecker import SpellChecker; spell = SpellChecker(); print('Spell checker ready!')"

echo.
echo Setup complete! You can now run emojer.bat to start the application.
pause

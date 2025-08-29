@echo off
echo Starting Emojer...
python emojer.py
if %errorlevel% neq 0 (
    echo.
    echo Error running Emojer. Please make sure you have run setup.bat first.
    pause
)

@echo off
cd /d "%~dp0"

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.8+
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Check deps
python -c "import rich" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Dependencies not installed. Please run setup.bat first.
    pause
    exit /b 1
)

python auto_lyrics.py
pause

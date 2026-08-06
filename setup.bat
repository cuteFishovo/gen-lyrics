@echo off
chcp 65001 >nul 2>&1
title Lyrics Tool - Setup
cd /d "%~dp0"

echo.
echo   ==============================================
echo     AI Lyrics Extractor - Environment Setup
echo   ==============================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% equ 0 goto :python_ok

:: Python not found - try to install
echo   [*] Python not found, installing...
echo.

:: Method 1: winget
winget --version >nul 2>&1
if %errorlevel% equ 0 (
    echo   Trying winget install...
    winget install Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements >nul 2>&1
)

:: Check again
python --version >nul 2>&1
if %errorlevel% equ 0 goto :python_ok

:: Method 2: download installer
echo   Trying direct download...
set "PY_URL=https://registry.npmmirror.com/-/binary/python/3.12.9/python-3.12.9-amd64.exe"
set "PY_INSTALLER=%TEMP%\python_installer.exe"

powershell -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PY_URL%' -OutFile '%PY_INSTALLER%'" >nul 2>&1

if not exist "%PY_INSTALLER%" goto :install_failed

echo   Installing Python (this may take a minute)...
start /wait "" "%PY_INSTALLER%" /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
del /q "%PY_INSTALLER%" 2>nul

:: Refresh PATH from registry
for /f "tokens=2*" %%a in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v PATH 2^>nul') do set "MP=%%b"
for /f "tokens=2*" %%a in ('reg query "HKCU\Environment" /v PATH 2^>nul') do set "UP=%%b"
set "PATH=%MP%;%UP%;%PATH%"

python --version >nul 2>&1
if %errorlevel% equ 0 goto :python_ok

:install_failed
echo   [ERROR] Failed to install Python automatically.
echo   Please install manually: https://www.python.org/downloads/
echo   (Check "Add Python to PATH" during install)
pause
exit /b 1

:python_ok
echo   [OK] Python is ready
echo.

:: Mirror
set "MIRROR=https://pypi.tuna.tsinghua.edu.cn/simple"
echo   [*] Mirror: %MIRROR%
echo.

:: Install deps
echo   [*] Installing dependencies (may take a few minutes)...
echo.
python -m pip install -r requirements.txt -i %MIRROR% --user --quiet
if %errorlevel% neq 0 (
    echo   [!] Retrying without --user...
    python -m pip install -r requirements.txt -i %MIRROR%
)
if %errorlevel% neq 0 (
    echo   [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo   [OK] Dependencies ready
echo.

:: Create folders
if not exist "music" mkdir "music"
if not exist "models" mkdir "models"

echo   Setup complete!
echo.
echo   Next steps:
echo     1. Put music files into "music" folder
echo     2. Double-click the launcher bat to start
echo.

pause

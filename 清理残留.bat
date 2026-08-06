@echo off
chcp 65001 >nul 2>&1
title Lyrics Tool - Cleanup
cd /d "%~dp0"

echo.
echo   ==============================================
echo     AI Lyrics Extractor - Cleanup
echo   ==============================================
echo.
echo   This will remove:
echo     [1] Model cache (models/)     - frees ~2GB
echo     [2] Vocal separation cache (separated/)
echo     [3] Python cache (__pycache__/ *.pyc)
echo     [4] Generated lyrics (.lrc / .txt)
echo.
echo   Music source files will NOT be deleted.
echo.

set /p CONFIRM="  Confirm cleanup? (y/n): "
if /i not "%CONFIRM%"=="y" (
    echo   Cancelled
    pause
    exit /b 0
)

echo.
echo   [*] Cleaning...

:: Models
if exist "models\" (
    echo   [1] Removing models/ ...
    rmdir /s /q "models" 2>nul
    mkdir "models" 2>nul
    echo   [OK] models/ cleared
) else (
    echo   [1] models/ not found, skip
)

:: Separated
if exist "separated\" (
    echo   [2] Removing separated/ ...
    rmdir /s /q "separated" 2>nul
    echo   [OK] separated/ removed
) else (
    echo   [2] separated/ not found, skip
)

:: Python cache
echo   [3] Cleaning Python cache ...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d" 2>nul
del /s /q *.pyc 2>nul
echo   [OK] Python cache cleaned

:: Generated lyrics
echo   [4] Cleaning generated lyrics ...
if exist "music\" (
    del /q "music\*.lrc" 2>nul
    del /q "music\*.txt" 2>nul
)
:: Also clean legacy music folder if it exists
for /d %%d in (*) do (
    del /q "%%d\*.lrc" 2>nul
    del /q "%%d\*.txt" 2>nul
)
echo   [OK] Lyrics files cleaned

:: Temp error files
del /q "_demucs_err.txt" 2>nul

echo.
echo   ==============================================
echo     Cleanup complete!
echo     Model will be re-downloaded on next use.
echo   ==============================================
echo.

pause

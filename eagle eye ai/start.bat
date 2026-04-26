@echo off
title AI Eagle Eye - Quick Start
color 0A

echo.
echo ================================================
echo    🦅 AI Eagle Eye - Quick Start
echo ================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo.
    echo Please install Python 3.11+ from:
    echo https://python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/3] Checking dependencies...
python -c "import customtkinter, cv2, ollama" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo ✓ Dependencies OK
)
echo.

echo [2/3] Creating storage folders...
if not exist storage mkdir storage
if not exist storage\recordings mkdir storage\recordings
if not exist storage\snapshots mkdir storage\snapshots
if not exist storage\logs mkdir storage\logs
echo ✓ Storage ready
echo.

echo [3/3] Starting AI Eagle Eye...
echo.
echo ================================================
echo    Application Starting...
echo ================================================
echo.
echo Controls:
echo   - Close window to exit
echo   - Settings: Configure cameras ^& email
echo   - Debug: Run diagnostics
echo.

python -m app.desktop_app

@echo off
title AI Eagle Eye
color 0A

echo ===============================================
echo    🦅 AI Eagle Eye
echo    License Plate ^& Face Recognition
echo ===============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Install Python 3.11+ from python.org
    pause
    exit /b 1
)

echo [INFO] Starting AI Eagle Eye...
echo.

:: Activate venv and run
cd backend
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    python -m app.desktop_app
) else (
    echo [ERROR] Virtual environment not found!
    echo.
    echo Run setup.bat first to install dependencies.
    echo.
    pause
)

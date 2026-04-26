@echo off
title AI Eagle Eye - Quick Setup
color 0B

echo ===============================================
echo    AI Eagle Eye - Quick Setup
echo ===============================================
echo.
echo This will set up AI Eagle Eye on your computer
echo.
pause

:: Check Python
echo [CHECK] Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed!
    echo.
    echo Please install Python 3.11 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

python --version
echo [OK] Python found
echo.

:: Create virtual environment
echo [SETUP] Creating virtual environment...
cd backend
if exist venv (
    echo [INFO] Virtual environment already exists
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)
echo.

:: Activate and install dependencies
echo [INSTALL] Installing dependencies...
echo This may take 5-10 minutes...
echo.
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ERROR] Installation failed!
    echo Please check the error messages above.
    echo.
    pause
    exit /b 1
)

echo.
echo [OK] Dependencies installed successfully
echo.

:: Create .env file
echo [CONFIG] Setting up configuration...
if exist .env (
    echo [INFO] Configuration file already exists
) else (
    copy .env.example .env
    echo [OK] Configuration file created
    echo.
    echo IMPORTANT: Please edit backend\.env with your email settings!
    echo.
)

echo.
echo ===============================================
echo    Setup Complete!
echo ===============================================
echo.
echo Next steps:
echo 1. Edit backend\.env with your email/SMS settings
echo 2. Run: run.bat to start AI Eagle Eye
echo.
echo For the full installer wizard, run:
echo    build_installer.bat
echo.
echo This requires Inno Setup:
echo https://jrsoftware.org/isdl.php
echo.
pause

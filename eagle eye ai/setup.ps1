# AI DVR Setup Script for Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI DVR - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[INFO] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[OK] $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.11+ from https://python.org" -ForegroundColor Yellow
    exit 1
}

# Check Node.js
Write-Host "[INFO] Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "[OK] Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Node.js is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setting up Backend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Setup backend
Set-Location backend

Write-Host "[INFO] Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv

Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

Write-Host "[INFO] Installing dependencies (this may take a few minutes)..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "[INFO] Copying environment file..." -ForegroundColor Yellow
if (!(Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "[OK] Created .env file" -ForegroundColor Green
} else {
    Write-Host "[INFO] .env file already exists" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setting up Frontend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Set-Location ..\frontend

Write-Host "[INFO] Installing npm dependencies..." -ForegroundColor Yellow
npm install

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "To start the application:" -ForegroundColor White
Write-Host "  1. Run: .\start.bat" -ForegroundColor Yellow
Write-Host "  2. Or manually:" -ForegroundColor Yellow
Write-Host "     - Backend: cd backend && .\venv\Scripts\Activate.ps1 && python -m uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host "     - Frontend: cd frontend && npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Access points:" -ForegroundColor White
Write-Host "  Frontend:  http://localhost:5173" -ForegroundColor Cyan
Write-Host "  Backend:   http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""

Set-Location ..

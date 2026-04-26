@echo off
title AI Eagle Eye - Cleanup Utility
color 0B

echo ===============================================
echo    AI Eagle Eye - Storage Cleanup
echo ===============================================
echo.

cd backend

:: Check if storage exists
if not exist "storage" (
    echo [ERROR] Storage folder not found!
    echo Run the application first to create storage.
    pause
    exit /b 1
)

:: Show current size
echo Current storage usage:
for /d %%i in (storage\*) do (
    echo   %%~ni: [calculating...]
)
echo.

:: Run cleanup
python cleanup.py --retention 7

echo.
echo Cleanup complete!
pause

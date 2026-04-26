@echo off
title AI Eagle Eye - Installer Builder
color 0A

echo ===============================================
echo    AI Eagle Eye - Installer Builder
echo ===============================================
echo.

:: Check if Inno Setup is installed
set "ISCC_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist "%ISCC_PATH%" (
    echo [ERROR] Inno Setup 6 not found!
    echo.
    echo Please install Inno Setup from:
    echo https://jrsoftware.org/isdl.php
    echo.
    echo Or install via winget:
    echo winget install JrSoftware.InnoSetup
    echo.
    pause
    exit /b 1
)

echo [INFO] Building AI Eagle Eye installer...
echo.

:: Create output directory
if not exist "installer_output" mkdir installer_output

:: Compile installer
echo [BUILD] Compiling installer...
"%ISCC_PATH%" "installer.iss"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ===============================================
    echo    SUCCESS!
    echo ===============================================
    echo.
    echo Installer created: installer_output\AI_Eagle_Eye_Setup_1.0.0.exe
    echo.
    echo You can now:
    echo 1. Run the installer to install AI Eagle Eye
    echo 2. Distribute the installer to other computers
    echo.
    echo The installer will:
    echo - Install AI Eagle Eye to Program Files
    echo - Create Start Menu shortcuts
    echo - Optionally create desktop shortcut
    echo - Optionally launch on Windows startup
    echo.
) else (
    echo.
    echo [ERROR] Build failed!
    echo Check the error messages above.
)

pause

@echo off
chcp 65001 >nul
title Build FF7 Locator
cd /d "%~dp0"

echo ============================================
echo   Building the FF7 location indicator as an exe
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found.
    echo During installation, enable "Add Python to PATH".
    pause
    exit /b 1
)

echo [1/3] Checking PyInstaller ...
python -m PyInstaller --version >nul 2>nul
if errorlevel 1 (
    echo     not present, installing ...
    python -m pip install --upgrade pip
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo Installation failed. Is there an internet connection?
        pause
        exit /b 1
    )
)

echo [2/3] Building the locator ...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

python -m PyInstaller ^
  --onefile ^
  --console ^
  --name FF7-Locator ^
  --add-data "field_to_card.json;." ^
  locator.py

if errorlevel 1 (
    echo.
    echo The build failed. See the message above.
    pause
    exit /b 1
)

echo [3/3] Done.
echo.
echo The file is here:  dist\FF7-Locator.exe
echo You can copy it to your desktop and start it by double-clicking.
echo.
pause

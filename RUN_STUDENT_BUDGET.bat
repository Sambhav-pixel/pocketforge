@echo off
title PocketForge - Student Budget (100% Pure Python)
cd /d "%~dp0"

echo ===================================================
echo     POCKETFORGE - 100%% PURE PYTHON EDITION
echo ===================================================
echo Zero JavaScript. Zero Java. Zero SQL. Zero JSON.
echo Starting Python app.py and launching browser...
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3 was not found in your system PATH.
    echo Please make sure Python 3 is installed.
    pause
    exit /b 1
)

python app.py
pause

@echo off
cd /d "%~dp0"

cls
echo [AI Doc Tool] Starting...
echo.
echo Please wait...
echo.
echo ========================================================
echo   AI Intelligent Document Assistant
echo ========================================================
echo.
echo Service is starting...
echo.
echo Once started, please open your browser and visit:
echo http://127.0.0.1:7860
echo ========================================================
echo.

D:\anaconda3\envs\doctool\python.exe app.py

echo.
echo Press any key to exit...
pause >nul

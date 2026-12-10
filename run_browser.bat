@echo off
setlocal
cd /d "%~dp0"
if not exist "..\Nandi\.venv\Scripts\python.exe" (
    echo Set up Nandi in the neighboring Nandi folder first. See README.md.
    pause
    exit /b 1
)
"..\Nandi\.venv\Scripts\python.exe" "%~dp0browser_window.py" %*
if errorlevel 1 pause

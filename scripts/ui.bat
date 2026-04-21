@echo off
setlocal
cd /d "%~dp0\.."

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found at .venv
    echo Run: scripts\setup.bat
    exit /b 1
)

".venv\Scripts\python.exe" -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Dependencies are missing. Run: scripts\setup.bat
    exit /b 1
)

".venv\Scripts\python.exe" -m streamlit run frontend\app.py

endlocal


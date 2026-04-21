@echo off
setlocal
cd /d "%~dp0\.."

echo Creating virtual environment (.venv) with Python 3.10+ ...
py -3.10 -m venv .venv
if errorlevel 1 (
    echo Failed to create venv with py -3.10. Trying py -3 ...
    py -3 -m venv .venv
)
if errorlevel 1 (
    echo Could not create virtual environment.
    exit /b 1
)

".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed.
    exit /b 1
)

echo Running quick unit tests...
".venv\Scripts\python.exe" -m pytest tests -q

echo Setup complete.
echo Next: scripts\train.bat
endlocal


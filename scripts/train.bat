@echo off
setlocal
cd /d "%~dp0\.."

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found at .venv
    echo Run: scripts\setup.bat
    exit /b 1
)

".venv\Scripts\python.exe" -c "import numpy" >nul 2>&1
if errorlevel 1 (
    echo Dependencies are missing. Run: scripts\setup.bat
    exit /b 1
)

set CUDA_AVAIL=0
for /f "tokens=*" %%i in ('".venv\Scripts\python.exe" -c "import torch; print(int(torch.cuda.is_available()))" 2^>nul') do set CUDA_AVAIL=%%i
if "%CUDA_AVAIL%"=="1" (
    set EMBEDDING_DEVICE=cuda
    set NLI_DEVICE=0
    echo [INFO] GPU detected, using CUDA
) else (
    set EMBEDDING_DEVICE=cpu
    set NLI_DEVICE=-1
    echo [INFO] No GPU found, using CPU
)

".venv\Scripts\python.exe" -m training.train --dataset_csv data\truthfulqa_hallucination.csv --model_path models\model.pkl --sample_limit 1000 --nli_batch_size 16 --embedding_device %EMBEDDING_DEVICE% --nli_device %NLI_DEVICE%

endlocal

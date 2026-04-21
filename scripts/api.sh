#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f ".venv/bin/python" ]; then
    echo "Virtual environment not found at .venv"
    echo "Run: scripts/setup.sh"
    exit 1
fi

if ! .venv/bin/python -c "import fastapi, uvicorn" >/dev/null 2>&1; then
    echo "Dependencies are missing. Run: scripts/setup.sh"
    exit 1
fi

CUDA_AVAILABLE=$(.venv/bin/python -c "import torch; print(int(torch.cuda.is_available()))" 2>/dev/null || echo "0")
if [ "$CUDA_AVAILABLE" = "1" ]; then
    export EMBEDDING_DEVICE=cuda
    export NLI_DEVICE=0
    echo "[INFO] GPU detected, using CUDA"
else
    export EMBEDDING_DEVICE=cpu
    export NLI_DEVICE=-1
    echo "[INFO] No GPU found, using CPU"
fi

.venv/bin/python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload

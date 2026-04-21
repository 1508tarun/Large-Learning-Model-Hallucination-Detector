#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f ".venv/bin/python" ]; then
    echo "Virtual environment not found at .venv"
    echo "Run: scripts/setup.sh"
    exit 1
fi

if ! .venv/bin/python -c "import numpy" >/dev/null 2>&1; then
    echo "Dependencies are missing. Run: scripts/setup.sh"
    exit 1
fi

CUDA_AVAILABLE=$(.venv/bin/python -c "import torch; print(int(torch.cuda.is_available()))" 2>/dev/null || echo "0")
if [ "$CUDA_AVAILABLE" = "1" ]; then
    EMBEDDING_DEVICE=cuda
    NLI_DEVICE=0
    echo "[INFO] GPU detected, using CUDA"
else
    EMBEDDING_DEVICE=cpu
    NLI_DEVICE=-1
    echo "[INFO] No GPU found, using CPU"
fi

.venv/bin/python -m training.train \
    --dataset_csv data/truthfulqa_hallucination.csv \
    --model_path models/model.pkl \
    --sample_limit 1000 \
    --nli_batch_size 16 \
    --embedding_device "$EMBEDDING_DEVICE" \
    --nli_device "$NLI_DEVICE"

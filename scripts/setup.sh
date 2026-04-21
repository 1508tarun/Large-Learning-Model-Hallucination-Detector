#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

echo "Creating virtual environment (.venv) with Python 3.10+ ..."
if ! python3.10 -m venv .venv 2>/dev/null; then
    echo "Failed with python3.10. Trying python3 ..."
    python3 -m venv .venv
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "Running quick unit tests..."
.venv/bin/python -m pytest tests -q

echo "Setup complete."
echo "Next: scripts/train.sh"

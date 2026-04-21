#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f ".venv/bin/python" ]; then
    echo "Virtual environment not found at .venv"
    echo "Run: scripts/setup.sh"
    exit 1
fi

if ! .venv/bin/python -c "import streamlit" >/dev/null 2>&1; then
    echo "Dependencies are missing. Run: scripts/setup.sh"
    exit 1
fi

.venv/bin/python -m streamlit run frontend/app.py

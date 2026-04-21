#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f ".venv/bin/python" ]; then
    echo "Virtual environment not found."
    echo "Run scripts/setup.sh first."
    exit 1
fi

.venv/bin/python scripts/super_run.py "$@"

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


def run_command(cmd, cwd=None):
    print(f"[RUN] {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed with code {result.returncode}: {' '.join(cmd)}")


def detect_cuda(venv_python: Path) -> bool:
    """Return True if CUDA is available in the venv's torch install."""
    result = subprocess.run(
        [str(venv_python), "-c", "import torch; print(int(torch.cuda.is_available()))"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() == "1"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Train model, start API, and open Streamlit UI in one command."
    )
    parser.add_argument("--skip_train", action="store_true", help="Skip training step.")
    parser.add_argument(
        "--embedding_device",
        default=None,
        help="cpu or cuda (auto-detected if not set)",
    )
    parser.add_argument(
        "--nli_device",
        type=int,
        default=None,
        help="-1 CPU, 0 GPU (auto-detected if not set)",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default="8000")
    return parser.parse_args()


def main():
    args = parse_args()
    root = Path(__file__).resolve().parents[1]

    # OS-aware venv path
    if sys.platform == "win32":
        venv_python = root / ".venv" / "Scripts" / "python.exe"
    else:
        venv_python = root / ".venv" / "bin" / "python"

    if not venv_python.exists():
        raise FileNotFoundError(
            "Virtual environment not found at .venv\n"
            "  Windows : scripts\\setup.bat\n"
            "  Linux   : scripts/setup.sh"
        )

    # Auto-detect GPU if not explicitly overridden
    if args.embedding_device is None or args.nli_device is None:
        cuda = detect_cuda(venv_python)
        if args.embedding_device is None:
            args.embedding_device = "cuda" if cuda else "cpu"
        if args.nli_device is None:
            args.nli_device = 0 if cuda else -1
        print(f"[INFO] GPU {'detected' if cuda else 'not found'} — using {args.embedding_device}")

    if not args.skip_train:
        run_command(
            [
                str(venv_python),
                "-m",
                "training.train",
                "--dataset_csv",
                "data/truthfulqa_hallucination.csv",
                "--model_path",
                "models/model.pkl",
                "--embedding_device",
                args.embedding_device,
                "--nli_device",
                str(args.nli_device),
            ],
            cwd=root,
        )

    env = os.environ.copy()
    env["EMBEDDING_DEVICE"] = args.embedding_device
    env["NLI_DEVICE"] = str(args.nli_device)

    api_proc = subprocess.Popen(
        [
            str(venv_python),
            "-m",
            "uvicorn",
            "api.main:app",
            "--host",
            args.host,
            "--port",
            args.port,
        ],
        cwd=root,
        env=env,
    )
    print("[INFO] Waiting for API startup...")
    time.sleep(5)

    try:
        run_command([str(venv_python), "-m", "streamlit", "run", "frontend/app.py"], cwd=root)
    finally:
        print("[INFO] Stopping API process...")
        api_proc.terminate()
        try:
            api_proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            api_proc.kill()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] {exc}")
        sys.exit(1)

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
LOGS_DIR = ROOT_DIR / "logs"

DEFAULT_DATASET_CSV = DATA_DIR / "truthfulqa_hallucination.csv"
DEFAULT_MODEL_PATH = MODELS_DIR / "model.pkl"
DEFAULT_LOG_FILE = LOGS_DIR / "app.log"


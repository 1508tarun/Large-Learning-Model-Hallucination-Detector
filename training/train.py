import argparse
import json
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd
from tqdm import tqdm

from src.config import DEFAULT_DATASET_CSV, DEFAULT_MODEL_PATH
from src.dataset import build_truthfulqa_dataset
from src.feature_extraction import EmbeddingExtractor
from src.fusion import fuse_features
from src.logger import setup_logger
from src.model import save_artifacts, train_logistic_regression
from src.nli import NLIFeatureExtractor
from src.preprocessing import clean_text
from src.similarity import cosine_similarity_pair


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train hallucination detection model")
    parser.add_argument("--dataset_csv", type=str, default=str(DEFAULT_DATASET_CSV))
    parser.add_argument("--model_path", type=str, default=str(DEFAULT_MODEL_PATH))
    parser.add_argument("--sample_limit", type=int, default=None)
    parser.add_argument("--overwrite_dataset", action="store_true")
    parser.add_argument("--log_file", type=str, default="logs/train.log")
    parser.add_argument("--embedding_model", type=str, default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--nli_model", type=str, default="facebook/bart-large-mnli")
    parser.add_argument(
        "--embedding_device",
        type=str,
        default=None,
        help="SentenceTransformer device, e.g. cpu or cuda",
    )
    parser.add_argument(
        "--nli_device",
        type=int,
        default=-1,
        help="Transformers pipeline device: -1 CPU, 0 GPU",
    )
    parser.add_argument(
        "--nli_batch_size",
        type=int,
        default=16,
        help="Batch size for NLI inference (reduce if memory errors)",
    )
    return parser.parse_args()


def build_feature_matrix(df: pd.DataFrame, logger, args: argparse.Namespace) -> np.ndarray:
    embedder = EmbeddingExtractor(model_name=args.embedding_model, device=args.embedding_device)
    nli = NLIFeatureExtractor(model_name=args.nli_model, device=args.nli_device)

    contexts: List[str] = [clean_text(x) for x in df["context"].tolist()]
    answers: List[str] = [clean_text(x) for x in df["answer"].tolist()]

    logger.info("Generating embeddings for %s samples...", len(df))
    context_vecs = embedder.encode(contexts)
    answer_vecs = embedder.encode(answers)

    logger.info("Running NLI model for %s samples...", len(df))
    features = []
    total = len(df)
    chunk = max(1, int(args.nli_batch_size))
    for start in tqdm(range(0, total, chunk), desc="Feature fusion"):
        end = min(start + chunk, total)
        batch_contexts = contexts[start:end]
        batch_answers = answers[start:end]
        batch_nli_scores = nli.batch_predict_scores(
            batch_contexts, batch_answers, batch_size=chunk
        )
        for idx, nli_scores in enumerate(batch_nli_scores):
            row_idx = start + idx
            sim = cosine_similarity_pair(context_vecs[row_idx], answer_vecs[row_idx])
            features.append(fuse_features(sim, nli_scores))

    return np.vstack(features)


def main() -> None:
    args = parse_args()
    logger = setup_logger("train", Path(args.log_file))
    logger.info("Starting training pipeline")

    dataset_csv = Path(args.dataset_csv)
    if not dataset_csv.exists() or args.overwrite_dataset:
        dataset_csv = build_truthfulqa_dataset(
            output_csv=dataset_csv,
            sample_limit=args.sample_limit,
            overwrite=args.overwrite_dataset,
        )

    df = pd.read_csv(dataset_csv)
    required_cols = {"context", "answer", "label"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Dataset must contain columns: {required_cols}")

    X = build_feature_matrix(df, logger, args)
    y = df["label"].astype(int).to_numpy()

    result = train_logistic_regression(X, y)
    artifacts = {
        "classifier": result["model"],
        "feature_schema": ["similarity", "contradiction", "neutral", "entailment"],
        "metrics": result["metrics"],
    }
    save_artifacts(Path(args.model_path), artifacts)

    logger.info("Model saved to %s", args.model_path)
    logger.info("Accuracy: %.4f", result["metrics"]["accuracy"])

    metrics_path = Path(args.model_path).with_suffix(".metrics.json")
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(result["metrics"], indent=2), encoding="utf-8")
    logger.info("Metrics saved to %s", metrics_path)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logger = setup_logger("train_error", Path("logs/train.log"))
        logger.exception("Training failed: %s", exc)
        raise


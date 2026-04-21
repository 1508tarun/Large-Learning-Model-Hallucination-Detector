from pathlib import Path
from typing import Optional

import pandas as pd
from datasets import load_dataset

from src.config import DEFAULT_DATASET_CSV
from src.logger import setup_logger
from src.preprocessing import clean_text


def build_truthfulqa_dataset(
    output_csv: Optional[Path] = None,
    sample_limit: Optional[int] = None,
    overwrite: bool = False,
) -> Path:
    """Download TruthfulQA and convert it to {context, answer, label} CSV."""
    output_csv = output_csv or DEFAULT_DATASET_CSV
    logger = setup_logger("dataset", Path("logs/dataset.log"))
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    if output_csv.exists() and not overwrite:
        logger.info("Dataset already exists at %s", output_csv)
        return output_csv

    logger.info("Downloading TruthfulQA dataset from Hugging Face...")
    ds = load_dataset("truthful_qa", "generation", split="validation")

    records = []
    for idx, row in enumerate(ds):
        question = clean_text(row.get("question", ""))
        correct_answers = row.get("correct_answers", []) or []
        incorrect_answers = row.get("incorrect_answers", []) or []

        for ans in correct_answers:
            answer = clean_text(ans)
            if question and answer:
                records.append({"context": question, "answer": answer, "label": 0})

        for ans in incorrect_answers:
            answer = clean_text(ans)
            if question and answer:
                records.append({"context": question, "answer": answer, "label": 1})

        if sample_limit and idx >= sample_limit:
            break

    if not records:
        raise ValueError("No records were generated from TruthfulQA.")

    df = pd.DataFrame(records).drop_duplicates().reset_index(drop=True)
    df.to_csv(output_csv, index=False)
    logger.info("Saved processed dataset to %s with %s rows", output_csv, len(df))
    return output_csv


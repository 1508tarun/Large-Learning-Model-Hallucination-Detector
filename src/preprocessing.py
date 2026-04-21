import re
from typing import List


def clean_text(text: str) -> str:
    """Clean text by lowercasing and stripping special characters."""
    if text is None:
        return ""
    text = str(text).strip().lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> List[str]:
    """Simple whitespace tokenization after cleaning."""
    cleaned = clean_text(text)
    return cleaned.split() if cleaned else []


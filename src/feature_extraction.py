import logging
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

logging.getLogger("sentence_transformers").setLevel(logging.WARNING)


class EmbeddingExtractor:
    """Extract sentence embeddings using all-MiniLM-L6-v2."""

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: str | None = None,
    ):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name, device=device)

    def encode(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, 384))
        return self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)


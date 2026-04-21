from typing import Dict

import numpy as np


def fuse_features(similarity: float, nli_scores: Dict[str, float]) -> np.ndarray:
    """Fuse similarity and NLI probabilities into one feature vector."""
    return np.array(
        [
            float(similarity),
            float(nli_scores.get("contradiction", 0.0)),
            float(nli_scores.get("neutral", 0.0)),
            float(nli_scores.get("entailment", 0.0)),
        ],
        dtype=float,
    )


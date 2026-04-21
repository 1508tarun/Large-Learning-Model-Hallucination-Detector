import numpy as np


def cosine_similarity_pair(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Compute cosine similarity for two vectors."""
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))


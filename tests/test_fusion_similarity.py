import numpy as np

from src.fusion import fuse_features
from src.similarity import cosine_similarity_pair


def test_cosine_similarity_pair():
    a = np.array([1.0, 0.0, 0.0])
    b = np.array([1.0, 0.0, 0.0])
    assert abs(cosine_similarity_pair(a, b) - 1.0) < 1e-8


def test_fuse_features_shape_and_order():
    vec = fuse_features(
        similarity=0.8,
        nli_scores={"contradiction": 0.1, "neutral": 0.2, "entailment": 0.7},
    )
    assert vec.shape == (4,)
    assert np.allclose(vec, np.array([0.8, 0.1, 0.2, 0.7]))


from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import numpy as np

from src.feature_extraction import EmbeddingExtractor
from src.fusion import fuse_features
from src.model import load_artifacts
from src.nli import NLIFeatureExtractor
from src.preprocessing import clean_text
from src.similarity import cosine_similarity_pair


@dataclass
class PredictionOutput:
    label: str
    confidence: float
    similarity: float
    nli_result: Dict[str, float]


class HallucinationDetectorPipeline:
    """End-to-end inference pipeline."""

    def __init__(self, model_path: str, embedding_device: str | None = None, nli_device: int = -1):
        self.artifacts = load_artifacts(Path(model_path))
        self.classifier = self.artifacts["classifier"]
        self.embedding_extractor = EmbeddingExtractor(device=embedding_device)
        self.nli_extractor = NLIFeatureExtractor(device=nli_device)
        self.label_map = {0: "non-hallucination", 1: "hallucination"}

    def _build_features(self, context: str, answer: str) -> Dict[str, object]:
        clean_context = clean_text(context)
        clean_answer = clean_text(answer)

        context_vec, answer_vec = self.embedding_extractor.encode([clean_context, clean_answer])
        similarity = cosine_similarity_pair(context_vec, answer_vec)
        nli_scores = self.nli_extractor.predict_scores(clean_context, clean_answer)
        features = fuse_features(similarity, nli_scores).reshape(1, -1)

        return {"features": features, "similarity": similarity, "nli_scores": nli_scores}

    _NLI_OVERRIDE_THRESHOLD = 0.9

    def predict(self, context: str, answer: str) -> PredictionOutput:
        bundle = self._build_features(context, answer)
        nli = bundle["nli_scores"]

        # NLI override: when contradiction or entailment is very high,
        # trust the NLI model directly over the logistic regression.
        if nli["contradiction"] >= self._NLI_OVERRIDE_THRESHOLD:
            pred_idx = 1  # hallucination
            confidence = nli["contradiction"]
        elif nli["entailment"] >= self._NLI_OVERRIDE_THRESHOLD:
            pred_idx = 0  # non-hallucination
            confidence = nli["entailment"]
        else:
            probs = self.classifier.predict_proba(bundle["features"])[0]
            pred_idx = int(np.argmax(probs))
            confidence = float(probs[pred_idx])

        label = self.label_map.get(pred_idx, "unknown")
        return PredictionOutput(
            label=label,
            confidence=confidence,
            similarity=float(bundle["similarity"]),
            nli_result=bundle["nli_scores"],
        )


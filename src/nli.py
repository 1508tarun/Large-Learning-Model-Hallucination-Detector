import logging
from typing import Dict, List

from transformers import pipeline

logging.getLogger("transformers").setLevel(logging.WARNING)


class NLIFeatureExtractor:
    """Get contradiction/neutral/entailment probabilities from MNLI model."""

    def __init__(self, model_name: str = "facebook/bart-large-mnli", device: int = -1):
        self.classifier = pipeline(
            "text-classification",
            model=model_name,
            top_k=None,
            device=device,
        )

    @staticmethod
    def _normalize_label(label: str) -> str:
        """Map model labels to canonical NLI labels."""
        normalized = label.lower().strip()
        mapping = {
            "label_0": "contradiction",
            "label_1": "neutral",
            "label_2": "entailment",
        }
        return mapping.get(normalized, normalized)

    def _parse_scores(self, raw_output) -> Dict[str, float]:
        # Handle both shapes:
        # - [{label, score}, ...]
        # - [[{label, score}, ...]]
        if isinstance(raw_output, list) and raw_output and isinstance(raw_output[0], list):
            raw = raw_output[0]
        elif isinstance(raw_output, list):
            raw = raw_output
        else:
            raw = [raw_output]

        scores = {}
        for item in raw:
            if isinstance(item, dict) and "label" in item and "score" in item:
                key = self._normalize_label(str(item["label"]))
                scores[key] = float(item["score"])

        return {
            "contradiction": scores.get("contradiction", 0.0),
            "neutral": scores.get("neutral", 0.0),
            "entailment": scores.get("entailment", 0.0),
        }

    def predict_scores(self, premise: str, hypothesis: str) -> Dict[str, float]:
        text = f"{premise} </s> {hypothesis}"
        raw_output = self.classifier(text)
        return self._parse_scores(raw_output)

    def batch_predict_scores(
        self, premises: List[str], hypotheses: List[str], batch_size: int = 16
    ) -> List[Dict[str, float]]:
        texts = [f"{p} </s> {h}" for p, h in zip(premises, hypotheses)]
        raw_outputs = self.classifier(texts, batch_size=batch_size, truncation=True)
        return [self._parse_scores(raw_output) for raw_output in raw_outputs]


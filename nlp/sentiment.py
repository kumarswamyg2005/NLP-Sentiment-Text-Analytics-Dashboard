"""Sentiment analysis using cardiffnlp/twitter-roberta-base-sentiment."""
from __future__ import annotations

from transformers import pipeline
import torch

MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment"

LABEL_MAP = {
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive",
}

_classifier = None


def load_model():
    global _classifier
    if _classifier is None:
        device = 0 if torch.cuda.is_available() else -1
        _classifier = pipeline(
            "sentiment-analysis",
            model=MODEL_NAME,
            device=device,
            return_all_scores=False,
        )
    return _classifier


def analyze_batch(texts: list[str], batch_size: int = 32) -> list[dict]:
    """Return list of {label, score} dicts — one per input text."""
    classifier = load_model()
    results = []
    for i in range(0, len(texts), batch_size):
        chunk = [t[:512] for t in texts[i : i + batch_size]]
        preds = classifier(chunk, truncation=True, max_length=512)
        for pred in preds:
            results.append(
                {
                    "label": LABEL_MAP[pred["label"]],
                    "score": round(pred["score"], 4),
                }
            )
    return results


def analyze_single(text: str) -> dict:
    """Convenience wrapper for a single text."""
    return analyze_batch([text])[0]

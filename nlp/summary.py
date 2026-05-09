"""Abstractive summarization using facebook/bart-large-cnn."""
from __future__ import annotations

from transformers import pipeline
import torch

MODEL_NAME = "facebook/bart-large-cnn"
MAX_INPUT_TOKENS = 1024

_summarizer = None


def load_model():
    global _summarizer
    if _summarizer is None:
        device = 0 if torch.cuda.is_available() else -1
        _summarizer = pipeline(
            "summarization",
            model=MODEL_NAME,
            device=device,
        )
    return _summarizer


def summarize_reviews(
    reviews: list[str],
    max_length: int = 150,
    min_length: int = 40,
) -> str:
    """Concatenate and summarize a group of reviews."""
    summarizer = load_model()
    combined = " ".join(reviews)
    # Trim to roughly max_input_tokens characters (4 chars ≈ 1 token)
    combined = combined[: MAX_INPUT_TOKENS * 4]

    word_count = len(combined.split())
    if word_count < 30:
        return combined.strip()

    result = summarizer(
        combined,
        max_length=max_length,
        min_length=min_length,
        do_sample=False,
        truncation=True,
    )
    return result[0]["summary_text"]


def summarize_single(text: str, max_length: int = 130, min_length: int = 30) -> str:
    """Summarize a single document."""
    return summarize_reviews([text], max_length=max_length, min_length=min_length)

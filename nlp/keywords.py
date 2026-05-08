"""Keyword and keyphrase extraction using KeyBERT + all-MiniLM-L6-v2."""
from __future__ import annotations

from collections import Counter

from keybert import KeyBERT

EMBED_MODEL = "all-MiniLM-L6-v2"

_kw_model = None


def load_model() -> KeyBERT:
    global _kw_model
    if _kw_model is None:
        _kw_model = KeyBERT(model=EMBED_MODEL)
    return _kw_model


def extract_keywords(
    texts: list[str],
    top_n: int = 5,
    ngram_range: tuple = (1, 2),
) -> list[list[dict]]:
    """Return per-document keyword lists [{keyword, score}]."""
    model = load_model()
    results = []
    for text in texts:
        raw = model.extract_keywords(
            text,
            keyphrase_ngram_range=ngram_range,
            stop_words="english",
            top_n=top_n,
            use_mmr=True,
            diversity=0.4,
        )
        results.append([{"keyword": kw, "score": round(sc, 4)} for kw, sc in raw])
    return results


def get_top_keywords(
    all_keywords: list[list[dict]], top_n: int = 20
) -> list[dict]:
    """Aggregate most frequent keywords across all documents."""
    counter: Counter = Counter()
    score_sum: dict[str, float] = {}
    for kws in all_keywords:
        for kw in kws:
            k = kw["keyword"].lower()
            counter[k] += 1
            score_sum[k] = score_sum.get(k, 0.0) + kw["score"]

    top = counter.most_common(top_n)
    return [
        {"keyword": kw, "count": cnt, "avg_score": round(score_sum[kw] / cnt, 4)}
        for kw, cnt in top
    ]

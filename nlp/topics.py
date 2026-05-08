"""Topic modeling using BERTopic with all-MiniLM-L6-v2 embeddings."""
from __future__ import annotations

from bertopic import BERTopic
from sentence_transformers import SentenceTransformer

EMBED_MODEL = "all-MiniLM-L6-v2"


def fit_topics(
    texts: list[str],
    nr_topics: int = 8,
) -> tuple[BERTopic, list[int], list[float]]:
    """Fit BERTopic and return (model, topic_ids, probabilities)."""
    embedding_model = SentenceTransformer(EMBED_MODEL)
    topic_model = BERTopic(
        embedding_model=embedding_model,
        nr_topics=nr_topics,
        verbose=True,
        calculate_probabilities=False,
    )
    topics, probs = topic_model.fit_transform(texts)
    return topic_model, topics, probs


def get_topic_info(topic_model: BERTopic) -> dict:
    """Return topic info dict: {topic_id: {name, count, words}}."""
    info_df = topic_model.get_topic_info()
    topic_info = {}
    for _, row in info_df.iterrows():
        tid = str(row["Topic"])
        words_raw = topic_model.get_topic(row["Topic"])
        words = (
            [{"word": w, "score": round(s, 4)} for w, s in words_raw[:10]]
            if words_raw
            else []
        )
        topic_info[tid] = {
            "name": row.get("Name", f"Topic {tid}"),
            "count": int(row["Count"]),
            "words": words,
        }
    return topic_info

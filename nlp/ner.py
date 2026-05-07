"""Named Entity Recognition using spaCy en_core_web_sm."""
from __future__ import annotations

from collections import Counter

import spacy

ENTITY_TYPES = {"PRODUCT", "ORG", "PERSON", "GPE", "LOC", "WORK_OF_ART", "NORP"}

_nlp = None


def load_model():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


def extract_entities(texts: list[str]) -> list[list[dict]]:
    """Return per-document entity lists [{text, type}]."""
    nlp = load_model()
    all_entities: list[list[dict]] = []
    for doc in nlp.pipe(texts, batch_size=64):
        entities = [
            {"text": ent.text.strip(), "type": ent.label_}
            for ent in doc.ents
            if ent.label_ in ENTITY_TYPES and len(ent.text.strip()) > 1
        ]
        all_entities.append(entities)
    return all_entities


def get_entity_frequencies(
    all_entities: list[list[dict]], top_n: int = 30
) -> tuple[list[dict], dict]:
    """Aggregate entity frequencies across all documents."""
    counter: Counter = Counter()
    type_counter: dict[str, Counter] = {}

    for entities in all_entities:
        for ent in entities:
            key = (ent["text"], ent["type"])
            counter[key] += 1
            type_counter.setdefault(ent["type"], Counter())
            type_counter[ent["type"]][ent["text"]] += 1

    top_entities = [
        {"text": text, "type": etype, "count": count}
        for (text, etype), count in counter.most_common(top_n)
    ]
    type_counts = {
        etype: [{"text": t, "count": c} for t, c in cnt.most_common(20)]
        for etype, cnt in type_counter.items()
    }
    return top_entities, type_counts

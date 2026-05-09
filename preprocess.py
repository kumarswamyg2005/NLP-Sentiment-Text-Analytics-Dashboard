"""
Run the full NLP pipeline on the reviews dataset and cache results.

Usage:
    python preprocess.py

Steps:
    1. Generate synthetic data (if not already present)
    2. Sentiment analysis  → cache/reviews_processed.csv
    3. Named Entity Recognition → cache/entities.json
    4. Keyword extraction  → cache/keywords.json
    5. Topic modeling      → cache/topics.json
    6. Topic summarization → cache/summaries.json
"""
import json
import sys
from pathlib import Path

import pandas as pd
from tqdm import tqdm

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
CACHE_DIR = ROOT / "cache"
CACHE_DIR.mkdir(exist_ok=True)


# ── helpers ─────────────────────────────────────────────────────────────────

def save_json(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
    print(f"  Saved {path}")


def load_json(path):
    with open(path) as f:
        return json.load(f)


# ── Step 0: generate data ────────────────────────────────────────────────────

reviews_csv = DATA_DIR / "reviews.csv"
if not reviews_csv.exists():
    print("\n[0/5] Generating synthetic dataset...")
    sys.path.insert(0, str(DATA_DIR))
    from generate_data import generate_dataset
    df = generate_dataset(1000)
    df.to_csv(reviews_csv, index=False)
    print(f"  Generated {len(df)} reviews → {reviews_csv}")
else:
    print(f"\n[0/5] Loading existing dataset from {reviews_csv}")
    df = pd.read_csv(reviews_csv)

texts = df["review_text"].tolist()
print(f"  Dataset size: {len(df)} reviews")


# ── Step 1: Sentiment analysis ───────────────────────────────────────────────

processed_csv = CACHE_DIR / "reviews_processed.csv"
if processed_csv.exists():
    print("\n[1/5] Sentiment cache found, loading...")
    df = pd.read_csv(processed_csv)
else:
    print("\n[1/5] Running sentiment analysis (cardiffnlp/twitter-roberta-base-sentiment)...")
    from nlp.sentiment import analyze_batch

    results = []
    batch_size = 32
    for i in tqdm(range(0, len(texts), batch_size), desc="Sentiment batches"):
        chunk = texts[i : i + batch_size]
        results.extend(analyze_batch(chunk, batch_size=batch_size))

    df["sentiment_label"] = [r["label"] for r in results]
    df["sentiment_score"] = [r["score"] for r in results]
    df.to_csv(processed_csv, index=False)
    print(f"  Saved → {processed_csv}")

texts = df["review_text"].tolist()


# ── Step 2: Named Entity Recognition ────────────────────────────────────────

entities_json = CACHE_DIR / "entities.json"
if entities_json.exists():
    print("\n[2/5] NER cache found, loading...")
else:
    print("\n[2/5] Running Named Entity Recognition (spaCy en_core_web_sm)...")
    from nlp.ner import extract_entities, get_entity_frequencies

    print("  Extracting entities...")
    all_entities = extract_entities(texts)
    top_entities, type_counts = get_entity_frequencies(all_entities, top_n=30)
    save_json(
        {"top_entities": top_entities, "type_counts": type_counts},
        entities_json,
    )


# ── Step 3: Keyword extraction ───────────────────────────────────────────────

keywords_json = CACHE_DIR / "keywords.json"
if keywords_json.exists():
    print("\n[3/5] Keywords cache found, loading...")
else:
    print("\n[3/5] Running keyword extraction (KeyBERT / all-MiniLM-L6-v2)...")
    from nlp.keywords import extract_keywords, get_top_keywords

    all_keywords = []
    for text in tqdm(texts, desc="Keyword extraction"):
        all_keywords.append(extract_keywords([text], top_n=5)[0])

    top_keywords = get_top_keywords(all_keywords, top_n=20)
    save_json(
        {"per_review": all_keywords, "top_keywords": top_keywords},
        keywords_json,
    )


# ── Step 4: Topic modeling ────────────────────────────────────────────────────

topics_json = CACHE_DIR / "topics.json"
if topics_json.exists():
    print("\n[4/5] Topics cache found, loading...")
    topics_data = load_json(topics_json)
    topic_assignments = topics_data["topic_assignments"]
else:
    print("\n[4/5] Fitting BERTopic (all-MiniLM-L6-v2 embeddings)...")
    from nlp.topics import fit_topics, get_topic_info

    topic_model, topic_assignments, _ = fit_topics(texts, nr_topics=8)
    topic_info = get_topic_info(topic_model)

    save_json(
        {
            "topic_assignments": topic_assignments,
            "topic_info": topic_info,
        },
        topics_json,
    )

df["topic"] = topic_assignments
df.to_csv(processed_csv, index=False)


# ── Step 5: Topic summaries ───────────────────────────────────────────────────

summaries_json = CACHE_DIR / "summaries.json"
if summaries_json.exists():
    print("\n[5/5] Summaries cache found, loading...")
else:
    print("\n[5/5] Generating topic summaries (facebook/bart-large-cnn)...")
    from nlp.summary import summarize_reviews

    topics_data = load_json(topics_json)
    topic_info = topics_data["topic_info"]
    summaries = {}

    for tid_str in tqdm(topic_info.keys(), desc="Topic summaries"):
        tid = int(tid_str)
        if tid == -1:
            continue
        topic_reviews = df[df["topic"] == tid]["review_text"].tolist()
        if not topic_reviews:
            continue
        sample = topic_reviews[:10]
        print(f"  Summarizing topic {tid} ({len(topic_reviews)} reviews)...")
        summaries[tid_str] = summarize_reviews(sample)

    save_json(summaries, summaries_json)


print("\nPreprocessing complete!")
print(f"  Processed CSV  : {processed_csv}")
print(f"  Entities       : {entities_json}")
print(f"  Keywords       : {keywords_json}")
print(f"  Topics         : {topics_json}")
print(f"  Summaries      : {summaries_json}")
print("\nRun the dashboard with: streamlit run app.py")

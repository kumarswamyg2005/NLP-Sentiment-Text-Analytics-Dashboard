"""FastAPI backend for the NLP Analytics Dashboard."""
import json
import sys
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

CACHE_DIR = ROOT / "cache"

app = FastAPI(title="NLP Analytics API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── lazy model singletons for live analysis ──────────────────────────────────

_sentiment_model = None
_ner_model = None
_keyword_model = None
_summary_model = None


def get_sentiment():
    global _sentiment_model
    if _sentiment_model is None:
        from nlp.sentiment import load_model
        _sentiment_model = load_model()
    return _sentiment_model


def get_ner():
    global _ner_model
    if _ner_model is None:
        from nlp.ner import load_model
        _ner_model = load_model()
    return _ner_model


def get_keywords():
    global _keyword_model
    if _keyword_model is None:
        from keybert import KeyBERT
        _keyword_model = KeyBERT(model="all-MiniLM-L6-v2")
    return _keyword_model


def get_summary():
    global _summary_model
    if _summary_model is None:
        from nlp.summary import load_model
        _summary_model = load_model()
    return _summary_model


# ── cache helpers ─────────────────────────────────────────────────────────────

def _check_cache():
    if not (CACHE_DIR / "reviews_processed.csv").exists():
        raise HTTPException(
            status_code=503,
            detail="No processed data found. Run: python preprocess.py",
        )


def _load_df() -> pd.DataFrame:
    df = pd.read_csv(CACHE_DIR / "reviews_processed.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


def _load_json(name: str):
    path = CACHE_DIR / name
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


# ── endpoints ─────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    ready = (CACHE_DIR / "reviews_processed.csv").exists()
    return {"status": "ok", "data_ready": ready}


@app.get("/api/stats")
def get_stats():
    _check_cache()
    df = _load_df()
    return {
        "total_reviews": len(df),
        "date_min": df["date"].min().strftime("%b %Y"),
        "date_max": df["date"].max().strftime("%b %Y"),
        "avg_rating": round(float(df["rating"].mean()), 2),
        "avg_confidence": round(float(df["sentiment_score"].mean()), 4),
        "categories": df["category"].value_counts().to_dict(),
        "sentiment_counts": df["sentiment_label"].value_counts().to_dict(),
    }


@app.get("/api/overview")
def get_overview():
    _check_cache()
    df = _load_df()

    sentiment_dist = (
        df["sentiment_label"].value_counts().reset_index()
    )
    sentiment_dist.columns = ["sentiment", "count"]

    df["week"] = df["date"].dt.to_period("W").apply(lambda x: str(x.start_time)[:10])
    trend = (
        df.groupby(["week", "sentiment_label"])
        .size()
        .reset_index(name="count")
        .to_dict(orient="records")
    )

    cat_sent = (
        df.groupby(["category", "sentiment_label"])
        .size()
        .reset_index(name="count")
        .to_dict(orient="records")
    )

    rating_dist = (
        df["rating"].value_counts().sort_index().reset_index()
    )
    rating_dist.columns = ["rating", "count"]

    return {
        "total_reviews": len(df),
        "avg_confidence": round(float(df["sentiment_score"].mean()), 4),
        "avg_rating": round(float(df["rating"].mean()), 2),
        "top_sentiment": df["sentiment_label"].mode()[0],
        "sentiment_distribution": sentiment_dist.to_dict(orient="records"),
        "sentiment_trend": trend,
        "sentiment_by_category": cat_sent,
        "rating_distribution": rating_dist.to_dict(orient="records"),
    }


@app.get("/api/entities")
def get_entities():
    _check_cache()
    data = _load_json("entities.json")
    if data is None:
        raise HTTPException(503, "Entity data not found. Run preprocess.py.")
    return data


@app.get("/api/keywords")
def get_keywords_endpoint():
    _check_cache()
    data = _load_json("keywords.json")
    if data is None:
        raise HTTPException(503, "Keyword data not found. Run preprocess.py.")
    return {"top_keywords": data["top_keywords"]}


@app.get("/api/topics")
def get_topics():
    _check_cache()
    data = _load_json("topics.json")
    summaries = _load_json("summaries.json") or {}
    if data is None:
        raise HTTPException(503, "Topic data not found. Run preprocess.py.")

    topic_info = data["topic_info"]
    for tid_str, info in topic_info.items():
        info["summary"] = summaries.get(tid_str, "")

    return {"topic_info": topic_info}


@app.get("/api/topics/{topic_id}")
def get_topic_detail(topic_id: int):
    _check_cache()
    data = _load_json("topics.json")
    summaries = _load_json("summaries.json") or {}
    if data is None:
        raise HTTPException(503, "Topic data not found.")

    tid_str = str(topic_id)
    topic_info = data["topic_info"]
    if tid_str not in topic_info:
        raise HTTPException(404, f"Topic {topic_id} not found.")

    df = _load_df()
    assignments = data["topic_assignments"]
    df["topic"] = assignments
    topic_reviews = df[df["topic"] == topic_id]

    cols = ["review_id", "product_name", "brand", "category", "review_text", "rating", "sentiment_label"]
    sample = topic_reviews[cols].head(10).to_dict(orient="records")

    return {
        "topic_id": topic_id,
        "topic_info": topic_info[tid_str],
        "summary": summaries.get(tid_str, ""),
        "sample_reviews": sample,
        "review_count": int(len(topic_reviews)),
    }


# ── live text analysis ────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    text: str


LABEL_MAP = {"LABEL_0": "negative", "LABEL_1": "neutral", "LABEL_2": "positive"}
ENTITY_TYPES = {"PRODUCT", "ORG", "PERSON", "GPE", "LOC", "WORK_OF_ART", "NORP"}


@app.post("/api/analyze")
def analyze_text(req: AnalyzeRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(400, "Text cannot be empty.")

    # Sentiment
    classifier = get_sentiment()
    pred = classifier(text[:512], truncation=True, max_length=512)[0]
    sentiment = {"label": LABEL_MAP[pred["label"]], "score": round(pred["score"], 4)}

    # NER
    nlp = get_ner()
    doc = nlp(text)
    entities = [
        {"text": ent.text.strip(), "type": ent.label_}
        for ent in doc.ents
        if ent.label_ in ENTITY_TYPES and len(ent.text.strip()) > 1
    ]

    # Keywords
    kw_model = get_keywords()
    raw_kw = kw_model.extract_keywords(
        text,
        keyphrase_ngram_range=(1, 2),
        stop_words="english",
        top_n=10,
        use_mmr=True,
        diversity=0.4,
    )
    keywords = [{"keyword": kw, "score": round(sc, 4)} for kw, sc in raw_kw]

    result = {"sentiment": sentiment, "entities": entities, "keywords": keywords}

    # Summary only for longer texts
    if len(text.split()) >= 50:
        summarizer = get_summary()
        summary = summarizer(
            text[: 1024 * 4],
            max_length=130,
            min_length=30,
            do_sample=False,
            truncation=True,
        )
        result["summary"] = summary[0]["summary_text"]

    return result

"""
service.py
----------
Thin service layer used by the web API. Every number returned here comes from the
existing project modules in `src/` (data loading, model, evaluation, GNews client).
Nothing is hardcoded and no ML logic is re-implemented.
"""

import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib  # noqa: E402
from sklearn.metrics import precision_recall_fscore_support  # noqa: E402

from src.data_preprocessing import MODEL_FILE, TEST_SET_FILE, load_training_data  # noqa: E402
from src.evaluate_model import evaluate  # noqa: E402
from src.news_api import NewsAPIError, get_random_news  # noqa: E402
from src.predict import classify_text, load_model  # noqa: E402
from src.train_model import RANDOM_STATE, TEST_SIZE  # noqa: E402

MAX_TEXT_CHARS = 5000
LOW_CONFIDENCE = 0.40  # same threshold as main.py


class ApiError(Exception):
    def __init__(self, status, message, code="error"):
        super().__init__(message)
        self.status, self.message, self.code = status, message, code


@lru_cache(maxsize=1)
def _model():
    return load_model()


@lru_cache(maxsize=1)
def _data():
    return load_training_data()


@lru_cache(maxsize=1)
def _test_set():
    return joblib.load(TEST_SET_FILE)


def _prediction(text):
    result = classify_text(text, _model())
    return {
        "category": result["category"],
        "confidence": result["confidence"],
        "top3": [{"category": c, "confidence": p} for c, p in result["top3"]],
        "known_words": bool(result["known_words"]),
        "low_confidence": result["confidence"] < LOW_CONFIDENCE,
    }


# --------------------------------------------------------------------------- endpoints
def overview(_body=None):
    data, test = _data(), _test_set()
    model = _model()
    classes = [str(c) for c in model.classes_]
    counts = data["label"].value_counts()
    test_counts = {c: test["labels"].count(c) for c in classes}
    total, n_test = len(data), len(test["texts"])
    tfidf, clf = model.named_steps["tfidf"], model.named_steps["classifier"]
    return {
        "total_samples": total,
        "train_samples": total - n_test,
        "test_samples": n_test,
        "num_categories": len(classes),
        "categories": [
            {
                "name": c,
                "total": int(counts.get(c, 0)),
                "test": test_counts[c],
                "train": int(counts.get(c, 0)) - test_counts[c],
            }
            for c in classes
        ],
        "model": {
            "name": "Logistic Regression",
            "features": "TF-IDF",
            "status": "Ready",
            "vocabulary_size": len(tfidf.vocabulary_),
            "ngram_range": list(tfidf.ngram_range),
            "stop_words": tfidf.stop_words,
            "regularization_c": clf.C,
            "test_size": TEST_SIZE,
            "random_state": RANDOM_STATE,
        },
    }


def classify(body):
    text = (body or {}).get("text", "")
    if not isinstance(text, str) or not text.strip():
        raise ApiError(400, "Enter a headline or article to classify.", "empty_input")
    if len(text) > MAX_TEXT_CHARS:
        raise ApiError(400, f"Text is too long. Keep it under {MAX_TEXT_CHARS} characters.", "too_long")
    return _prediction(text)


def live_news(_body=None):
    try:
        article = get_random_news()
    except NewsAPIError as error:
        message = str(error)
        if "key is missing" in message:
            raise ApiError(503, "The GNews API key is not configured on the server. "
                                "Set the NEWS_API_KEY environment variable and redeploy.", "api_key_missing")
        if "rejected the API key" in message:
            raise ApiError(503, message, "api_key_invalid")
        if "limit reached" in message:
            raise ApiError(429, message, "rate_limited")
        raise ApiError(502, message, "news_unavailable")
    return {
        "headline": article["headline"],
        "description": article["description"],
        "source": article["source"],
        "published": article["published"],
        "prediction": _prediction(article["text"]),
    }


def performance(_body=None):
    results = evaluate()  # existing evaluation code, held-out test set
    model, test = _model(), _test_set()
    classes = [str(c) for c in model.classes_]
    predicted = model.predict(test["texts"])
    p, r, f, s = precision_recall_fscore_support(
        test["labels"], predicted, labels=classes, zero_division=0
    )
    matrix = results["confusion_matrix"]
    return {
        "num_test_samples": results["num_test_samples"],
        "accuracy": float(results["accuracy"]),
        "macro_precision": float(results["macro_precision"]),
        "macro_recall": float(results["macro_recall"]),
        "macro_f1": float(results["macro_f1"]),
        "report_text": results["report_text"],
        "classes": classes,
        "per_class": [
            {"category": c, "precision": float(p[i]), "recall": float(r[i]),
             "f1": float(f[i]), "support": int(s[i])}
            for i, c in enumerate(classes)
        ],
        "confusion_matrix": [[int(v) for v in row] for row in matrix.values.tolist()],
    }


def dataset(_body=None):
    data = _data()
    return {
        "total": len(data),
        "categories": [{"name": str(k), "count": int(v)} for k, v in data["label"].value_counts().sort_index().items()],
        "rows": [{"id": i + 1, "text": t, "category": c} for i, (t, c) in enumerate(zip(data["text"], data["label"]))],
    }


# route name -> (allowed method, function, cacheable)
ROUTES = {
    "overview": ("GET", overview, True),
    "classify": ("POST", classify, False),
    "news": ("GET", live_news, False),
    "performance": ("GET", performance, True),
    "dataset": ("GET", dataset, True),
}

"""
train_model.py
--------------
Trains the news classifier and saves it to the 'models' folder.

Model = TF-IDF vectorizer + Logistic Regression, combined in one scikit-learn
Pipeline. Because the vectorizer is INSIDE the pipeline, it is fitted only on
the training texts, so no information from the test set leaks into training.
"""

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.data_preprocessing import (
    MODEL_FILE,
    MODELS_DIR,
    TEST_SET_FILE,
    load_training_data,
)

TEST_SIZE = 0.2      # 20% of the samples are kept aside for testing
RANDOM_STATE = 42    # makes the split repeatable


def build_pipeline():
    """Create an untrained TF-IDF + Logistic Regression pipeline."""
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,          # "Cricket" and "cricket" are the same word
                    stop_words="english",    # ignore very common words such as "the", "is"
                    ngram_range=(1, 2),      # use single words and two-word phrases
                    sublinear_tf=True,       # dampen the effect of repeated words
                ),
            ),
            (
                "classifier",
                # C controls regularisation: a larger C lets the model trust the
                # training words more (C=10 gives clearer probabilities than the default 1).
                LogisticRegression(C=10, max_iter=1000),
            ),
        ]
    )


def train_and_save():
    """
    Full training workflow. Returns a short summary dictionary.

    Steps:
      1. Read the Excel file into (text, label) rows.
      2. Split into training and test sets (stratified: every category keeps
         the same proportion in both sets).
      3. Fit the pipeline on the TRAINING set only.
      4. Save the pipeline and the untouched test set to the models folder.
    """
    # Step 1: load data (may raise DataError, which main.py shows to the user)
    data = load_training_data()

    # Step 2: split BEFORE fitting anything, to prevent data leakage
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        data["text"],
        data["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data["label"],
    )

    # Step 3: train
    pipeline = build_pipeline()
    pipeline.fit(train_texts, train_labels)

    # Step 4: save the model and the held-out test set.
    # The test set is saved so that "Evaluate Model" always uses samples the
    # model has never seen, even if the Excel file is edited later.
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(pipeline, MODEL_FILE)
    joblib.dump({"texts": test_texts.tolist(), "labels": test_labels.tolist()}, TEST_SET_FILE)

    return {
        "total_samples": len(data),
        "train_samples": len(train_texts),
        "test_samples": len(test_texts),
        "categories": sorted(data["label"].unique()),
        "model_path": MODEL_FILE,
    }

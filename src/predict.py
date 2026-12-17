"""
predict.py
----------
Loads the saved model and predicts the category of a piece of news text.
No internet connection is needed for this module.
"""

import joblib

from src.data_preprocessing import MODEL_FILE, clean_text


class ModelNotFoundError(Exception):
    """Raised when the trained model file is missing or cannot be loaded."""


def load_model():
    """Load the trained pipeline from the models folder."""
    if not MODEL_FILE.exists():
        raise ModelNotFoundError(
            "No trained model found.\n"
            "Please choose option 1 (Train Machine Learning Model) from the main menu first."
        )

    try:
        return joblib.load(MODEL_FILE)
    except Exception as error:
        raise ModelNotFoundError(
            f"The saved model could not be loaded ({error}).\n"
            "This can happen after updating scikit-learn. "
            "Please choose option 1 to train the model again."
        )


def classify_text(text, pipeline=None):
    """
    Predict the category of 'text'.

    Returns a dictionary:
        {
          "category":   predicted category name,
          "confidence": probability of that category (0 to 1),
          "top3":       list of (category, probability) for the 3 most likely categories,
          "known_words": False if none of the words were seen during training
        }
    """
    text = clean_text(text)
    if not text:
        raise ValueError("The news text is empty.")

    if pipeline is None:
        pipeline = load_model()

    # If the text has no word that the model knows, the prediction is just a
    # guess, so we remember that and warn the user later.
    vectorizer = pipeline.named_steps["tfidf"]
    known_words = vectorizer.transform([text]).nnz > 0

    # predict_proba gives one probability per category
    probabilities = pipeline.predict_proba([text])[0]
    classes = pipeline.classes_

    ranked = sorted(zip(classes, probabilities), key=lambda pair: pair[1], reverse=True)
    best_category, best_probability = ranked[0]

    return {
        "category": str(best_category),
        "confidence": float(best_probability),
        "top3": [(str(name), float(prob)) for name, prob in ranked[:3]],
        "known_words": known_words,
    }

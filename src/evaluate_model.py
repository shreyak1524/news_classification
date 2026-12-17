"""
evaluate_model.py
-----------------
Evaluates the saved model on the held-out test set that was created during
training. These samples were NOT used to train the model.

All numbers are computed from the real predictions; nothing is hardcoded.
"""

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

from src.data_preprocessing import TEST_SET_FILE
from src.predict import ModelNotFoundError, load_model


def evaluate():
    """
    Load the model and test set, predict, and return the results as a dictionary.

    Raises ModelNotFoundError if the model has not been trained yet.
    """
    pipeline = load_model()

    if not TEST_SET_FILE.exists():
        raise ModelNotFoundError(
            "The saved test set was not found. Please train the model again (option 1)."
        )

    try:
        test_set = joblib.load(TEST_SET_FILE)
        test_texts = test_set["texts"]
        true_labels = test_set["labels"]
    except Exception as error:
        raise ModelNotFoundError(
            f"The saved test set could not be read ({error}). Please train the model again (option 1)."
        )

    # Predict the category of every test sample
    predicted_labels = pipeline.predict(test_texts)
    classes = list(pipeline.classes_)  # category names in a fixed order

    # Overall accuracy
    accuracy = accuracy_score(true_labels, predicted_labels)

    # Macro average = every category counts equally (good when classes are balanced)
    precision, recall, f1, _ = precision_recall_fscore_support(
        true_labels, predicted_labels, average="macro", zero_division=0
    )

    # Per-category precision / recall / F1 as a printable table
    report_text = classification_report(
        true_labels, predicted_labels, labels=classes, digits=3, zero_division=0
    )

    # Confusion matrix: rows = actual category, columns = predicted category
    matrix = confusion_matrix(true_labels, predicted_labels, labels=classes)
    matrix_table = pd.DataFrame(matrix, index=classes, columns=classes)

    return {
        "num_test_samples": len(test_texts),
        "accuracy": accuracy,
        "macro_precision": precision,
        "macro_recall": recall,
        "macro_f1": f1,
        "report_text": report_text,
        "confusion_matrix": matrix_table,
    }


def print_evaluation(results):
    """Print the evaluation results in a readable form."""
    print(f"\nTest samples used: {results['num_test_samples']}")
    print(f"Accuracy:          {results['accuracy']:.4f}  ({results['accuracy'] * 100:.2f}%)")
    print(f"Macro precision:   {results['macro_precision']:.4f}")
    print(f"Macro recall:      {results['macro_recall']:.4f}")
    print(f"Macro F1-score:    {results['macro_f1']:.4f}")

    print("\nClassification report (per category):")
    print(results["report_text"])

    print("Confusion matrix (rows = actual category, columns = predicted category):")
    with pd.option_context("display.width", 200, "display.max_columns", None):
        print(results["confusion_matrix"].to_string())
    print()

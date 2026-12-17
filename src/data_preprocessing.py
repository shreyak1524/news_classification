"""
data_preprocessing.py
---------------------
Reads the Excel training file and converts it into a simple
"text + label" table that scikit-learn can use.

Excel layout (one category per column):

    | Politics | Sports | Technology | ...
    | headline | headline | headline | ...

Output layout (one sample per row):

    | text     | label      |
    | headline | Politics   |
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Paths (relative to the project folder, so the project works anywhere)
# ---------------------------------------------------------------------------
# This file lives in <project>/src/, so the project folder is one level up.
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "news_training_data.xlsx"
MODELS_DIR = PROJECT_DIR / "models"
MODEL_FILE = MODELS_DIR / "news_classifier.joblib"      # the trained pipeline
TEST_SET_FILE = MODELS_DIR / "test_set.joblib"          # held-out test samples

# Each category needs a few samples, otherwise we cannot split the data fairly.
MIN_SAMPLES_PER_CATEGORY = 10


class DataError(Exception):
    """Raised when the Excel file is missing or does not have a usable format."""


def clean_text(text):
    """Convert a cell value to a tidy string (extra spaces removed)."""
    return " ".join(str(text).split())


def load_training_data(file_path=DATA_FILE):
    """
    Load the Excel file and return a DataFrame with the columns 'text' and 'label'.

    Raises DataError with a helpful message if something is wrong.
    """
    file_path = Path(file_path)

    # 1. The file must exist.
    if not file_path.exists():
        raise DataError(
            f"Training data file not found:\n  {file_path}\n"
            "Make sure 'news_training_data.xlsx' is inside the 'data' folder."
        )

    # 2. The file must be readable as an Excel workbook.
    try:
        # sheet_name=0 means "the first sheet". Empty cells become NaN.
        sheet = pd.read_excel(file_path, sheet_name=0, engine="openpyxl")
    except PermissionError:
        raise DataError(
            "Cannot open the Excel file. If it is open in Excel, close it and try again."
        )
    except Exception as error:
        raise DataError(
            f"The Excel file could not be read. Is it a valid .xlsx file?\nDetails: {error}"
        )

    # 3. Turn every column into (text, label) rows.
    rows = []
    for column_name in sheet.columns:
        label = str(column_name).strip()

        # Ignore blank/unnamed columns (pandas names them 'Unnamed: 3', etc.).
        if not label or label.lower().startswith("unnamed"):
            continue

        # dropna() removes the empty cells of this column.
        for cell in sheet[column_name].dropna():
            text = clean_text(cell)
            if text:  # skip cells that only contain spaces
                rows.append({"text": text, "label": label})

    data = pd.DataFrame(rows, columns=["text", "label"])

    if data.empty:
        raise DataError(
            "The Excel file has no training samples. "
            "Put category names in row 1 and headlines below them."
        )

    # 4. Remove exact duplicates so the same sentence cannot end up in both the
    #    training set and the test set (this would make the results look better
    #    than they really are).
    data = data.drop_duplicates(subset="text", keep="first").reset_index(drop=True)

    # 5. Check that we have at least two categories with enough samples.
    counts = data["label"].value_counts()
    if len(counts) < 2:
        raise DataError("At least two category columns are needed to train a classifier.")

    too_small = counts[counts < MIN_SAMPLES_PER_CATEGORY]
    if not too_small.empty:
        names = ", ".join(f"{name} ({n})" for name, n in too_small.items())
        raise DataError(
            f"Each category needs at least {MIN_SAMPLES_PER_CATEGORY} samples. "
            f"Too few samples in: {names}"
        )

    return data

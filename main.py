"""
main.py
-------
Terminal menu for the News Topic Classification project.

Run with:   python main.py
"""

import sys
import textwrap

from src.data_preprocessing import DataError
from src.evaluate_model import evaluate, print_evaluation
from src.news_api import NewsAPIError, get_random_news
from src.predict import ModelNotFoundError, classify_text, load_model
from src.train_model import train_and_save

LINE = "=" * 45
THIN_LINE = "-" * 45

# Below this confidence we add a gentle warning to the result.
LOW_CONFIDENCE = 0.40


def show_main_menu():
    print()
    print(LINE)
    print("       NEWS TOPIC CLASSIFICATION SYSTEM")
    print(LINE)
    print("1. Train Machine Learning Model")
    print("2. Evaluate Model")
    print("3. Classify News")
    print("4. Exit")
    print(LINE)


def show_classify_menu():
    print()
    print(THIN_LINE)
    print("             CLASSIFY NEWS")
    print(THIN_LINE)
    print("1. Enter My Own News")
    print("2. Get Random News from API")
    print("3. Back to Main Menu")
    print(THIN_LINE)


def ask_choice(valid_choices):
    """Ask for a menu choice until the user types one of the valid options."""
    while True:
        choice = input("Enter your choice: ").strip()
        if choice in valid_choices:
            return choice
        print(f"Invalid choice. Please enter one of: {', '.join(valid_choices)}")


def show_prediction(result):
    """Print the predicted category (and how sure the model is)."""
    print(f"\nPredicted Category: {result['category']}")
    print(f"Confidence: {result['confidence'] * 100:.1f}%")

    top3 = ", ".join(f"{name} {prob * 100:.1f}%" for name, prob in result["top3"])
    print(f"Top 3: {top3}")

    if not result["known_words"]:
        print("Note: none of these words appeared in the training data, so this is only a guess.")
    elif result["confidence"] < LOW_CONFIDENCE:
        print("Note: the model is not very sure about this one.")


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------
def action_train():
    print("\nTraining the model from the Excel file...")
    try:
        summary = train_and_save()
    except DataError as error:
        print(f"\nERROR: {error}")
        return

    print("\nTraining complete.")
    print(f"Categories ({len(summary['categories'])}): {', '.join(summary['categories'])}")
    print(f"Total samples: {summary['total_samples']}")
    print(f"Training samples: {summary['train_samples']}")
    print(f"Test samples (kept aside): {summary['test_samples']}")
    print(f"Model saved to: {summary['model_path']}")
    print("Choose option 2 to see how well the model performs.")


def action_evaluate():
    print("\nEvaluating the model on the held-out test samples...")
    try:
        results = evaluate()
    except ModelNotFoundError as error:
        print(f"\nERROR: {error}")
        return
    print_evaluation(results)


def action_manual_news(model):
    print()
    text = input("Enter news headline or article:\n").strip()
    if not text:
        print("Nothing was entered. Please type a headline or paste an article.")
        return

    result = classify_text(text, model)
    show_prediction(result)


def action_api_news(model):
    print("\nFetching news from API...")
    try:
        article = get_random_news()
    except NewsAPIError as error:
        print(f"\n{error}")
        return

    # Show the article
    print("\nNEWS ARTICLE")
    print(THIN_LINE)
    print(f"Headline: {article['headline']}")
    if article["description"]:
        wrapped = textwrap.fill(article["description"], width=60, subsequent_indent="")
        print(f"Description: {wrapped}")
    print(f"Source: {article['source']}")
    if article["published"]:
        print(f"Published: {article['published'].replace('T', ' ').replace('Z', ' UTC')}")

    # The category comes from OUR trained model, not from the API
    result = classify_text(article["text"], model)
    show_prediction(result)
    print(THIN_LINE)


def action_classify():
    """Submenu for option 3 of the main menu."""
    # Load the saved model once; no retraining needed.
    try:
        model = load_model()
    except ModelNotFoundError as error:
        print(f"\nERROR: {error}")
        return

    while True:
        show_classify_menu()
        choice = ask_choice(["1", "2", "3"])

        if choice == "1":
            action_manual_news(model)
        elif choice == "2":
            action_api_news(model)
        else:
            return  # back to main menu


def main():
    # Make sure unusual characters in news text can never crash printing on Windows.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    while True:
        show_main_menu()
        choice = ask_choice(["1", "2", "3", "4"])

        if choice == "1":
            action_train()
        elif choice == "2":
            action_evaluate()
        elif choice == "3":
            action_classify()
        else:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or Ctrl+Z / end of input: leave quietly
        print("\n\nGoodbye!")

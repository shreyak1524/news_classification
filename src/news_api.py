"""
news_api.py
-----------
Fetches current news from NewsAPI.org (https://newsapi.org) and picks one
article at random.

IMPORTANT: this module only DOWNLOADS news. It never decides the category.
The category shown to the user always comes from the local ML model.
"""


"""
news_api.py
Fetches news using GNews API and selects a random article.
The ML model predicts the category.
"""

import os
import random
import requests
from dotenv import load_dotenv

from src.data_preprocessing import PROJECT_DIR

API_URL = "https://gnews.io/api/v4/top-headlines"
REQUEST_TIMEOUT_SECONDS = 20


class NewsAPIError(Exception):
    """Error while fetching news from GNews."""


def load_settings():
    """Load the GNews API key from the project .env file."""
    load_dotenv(PROJECT_DIR / ".env", override=True)

    api_key = os.getenv("NEWS_API_KEY", "").strip()

    if not api_key or api_key == "your_api_key_here":
        raise NewsAPIError(
            "GNews API key is missing. Add your key to the .env file."
        )

    return api_key


def fetch_articles(api_key, country="in", category=""):
    """Fetch articles from GNews."""

    params = {
        "apikey": api_key,
        "lang": "en",
        "max": 10,
    }

    # Use the requested country when provided.
    if country:
        params["country"] = country.lower()

    # Leave category empty to get general headlines.
    if category:
        params["category"] = category.lower()

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        raise NewsAPIError("The news server timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise NewsAPIError(
            "Could not connect. Please check your internet connection."
        )
    except requests.exceptions.RequestException as error:
        raise NewsAPIError(f"News request failed: {error}")

    try:
        body = response.json()
    except ValueError:
        raise NewsAPIError("The news server returned an invalid response.")

    if response.status_code in (401, 403):
        raise NewsAPIError(
            "GNews rejected the API key. Check your key at https://gnews.io/"
        )

    if response.status_code == 429:
        raise NewsAPIError(
            "GNews request limit reached. Please try again later."
        )

    if response.status_code != 200:
        message = body.get("errors", body.get("message", "Unknown error"))
        raise NewsAPIError(
            f"GNews API error (HTTP {response.status_code}): {message}"
        )

    articles = body.get("articles", [])

    # Keep only articles with usable headlines.
    articles = [
        article for article in articles
        if isinstance(article, dict)
        and article.get("title")
        and article["title"] != "[Removed]"
    ]

    return articles


def _clean_title(title):
    """Remove a trailing source name when present."""
    head, separator, tail = title.rpartition(" - ")

    if separator and 0 < len(tail) <= 40:
        return head.strip() or title

    return title


def get_random_news():
    """
    Return one random article with headline, description,
    source, published date, and text for the ML model.
    """

    api_key = load_settings()

    # Try several countries if one returns no articles.
    articles = []

    for country in ["in", "gb", "ca", "au", "us"]:
        articles = fetch_articles(api_key, country, "")

        if articles:
            break

    if not articles:
        raise NewsAPIError(
            "No articles were returned. Please try again later."
        )

    article = random.choice(articles)

    headline = _clean_title(article["title"].strip())
    description = (article.get("description") or "").strip()

    source_info = article.get("source") or {}
    source = (
        source_info.get("name") or "Unknown"
    ).strip()

    published = (article.get("publishedAt") or "").strip()

    text = (
        f"{headline}. {description}"
        if description else headline
    )

    return {
        "headline": headline,
        "description": description,
        "source": source,
        "published": published,
        "text": text,
    }

import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
KB_FILE = BASE_DIR / "data" / "knowledge_base.json"


def load_knowledge_base():
    """Load the synthetic LRI knowledge base."""

    with KB_FILE.open("r", encoding="utf-8") as file:
        articles = json.load(file)

    if not isinstance(articles, list):
        raise ValueError("Knowledge base must be a list")

    return articles


def normalize(text):
    """Convert text into searchable words."""

    return set(
        re.findall(
            r"[a-z0-9]+",
            str(text or "").lower()
        )
    )


def search_knowledge_base(
    service_id,
    query,
    limit=5
):
    """
    Search knowledge articles for a service.

    Only current articles marked safe for
    agent replies can return troubleshooting steps.
    """

    articles = load_knowledge_base()
    query_words = normalize(query)

    results = []

    for article in articles:

        # Only search the requested service
        if article.get("service_id") != service_id:
            continue

        title = article.get("title", "")
        symptoms = article.get("symptoms", [])

        searchable_text = (
            title + " " + " ".join(symptoms)
        )

        article_words = normalize(searchable_text)

        matching_words = query_words & article_words

        if not matching_words:
            continue

        is_current = (
            article.get("status") == "current"
        )

        is_safe = (
            article.get("safe_for_agent_reply") is True
        )

        result = {
            "kb_id": article.get("kb_id"),
            "title": title,
            "service_id": service_id,
            "matching_terms": sorted(matching_words),
            "match_score": len(matching_words),
            "status": article.get("status"),
            "safe_for_agent_reply": is_safe,
            "last_reviewed": article.get("last_reviewed"),
            "steps": (
                article.get("steps", [])
                if is_current and is_safe
                else []
            )
        }

        results.append(result)

    return sorted(
        results,
        key=lambda item: item["match_score"],
        reverse=True
    )[:limit]
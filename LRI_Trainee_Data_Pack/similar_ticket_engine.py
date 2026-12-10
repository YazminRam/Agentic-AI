import csv
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

HISTORY_FILE = (
    BASE_DIR / "data" / "ticket_history.csv"
)


def normalize_text(text):

    words = re.findall(
        r"[a-z0-9]+",
        str(text or "").lower()
    )

    stopwords = {
        "the", "and", "for", "with",
        "from", "this", "that", "have",
        "been", "since", "every",
        "today", "yesterday", "please",
        "help", "issue", "problem"
    }

    return {
        word
        for word in words
        if len(word) > 2 and word not in stopwords
    }


def load_ticket_history():

    with HISTORY_FILE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def find_similar_tickets(
    ticket,
    service_id,
    limit=5
):

    history = load_ticket_history()

    ticket_text = (
        str(ticket.get("subject", "")) + " " +
        str(ticket.get("description", ""))
    )

    ticket_words = normalize_text(ticket_text)

    matches = []

    for historical_ticket in history:

        if (
            historical_ticket.get("service_id")
            != service_id
        ):
            continue

        historical_text = (
            str(historical_ticket.get("subject", "")) + " " +
            str(historical_ticket.get("description", ""))
        )

        historical_words = normalize_text(
            historical_text
        )

        shared_words = (
            ticket_words & historical_words
        )

        if not shared_words:
            continue

        union_words = (
            ticket_words | historical_words
        )

        similarity = (
            len(shared_words) / len(union_words)
            if union_words else 0
        )

        historical_id = historical_ticket.get("history_id")

        if not historical_id:
            continue

        matches.append({
            "ticket_id": historical_ticket.get(
                "history_id"
            ),
            "service_id": service_id,
            "similarity_score": round(
                similarity, 3
            ),
            "shared_terms": sorted(
                shared_words
            ),
            "resolution_summary": (
                historical_ticket.get(
                    "resolution_summary"
                )
            )
        })

    matches.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return matches[:limit]
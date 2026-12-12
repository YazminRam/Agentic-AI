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

def find_current_duplicates(ticket, limit=5):
    """
    Find earlier tickets from the same requester
    that may describe the same issue.

    Returns candidates, not confirmed duplicates.
    """

    import csv
    from pathlib import Path

    inbox_file = (
        Path(__file__).resolve().parent
        / "data"
        / "tickets_inbox.csv"
    )

    with open(
        inbox_file,
        newline="",
        encoding="utf-8"
    ) as file:
        tickets = list(csv.DictReader(file))

    current_text = (
        ticket.get("subject", "") + " " +
        ticket.get("description", "")
    )

    current_words = normalize_text(current_text)
    candidates = []

    for other in tickets:

        if other["ticket_id"] == ticket["ticket_id"]:
            continue

        if other["created_utc"] >= ticket["created_utc"]:
            continue

        if other["requester_id"] != ticket["requester_id"]:
            continue

        other_text = (
            other.get("subject", "") + " " +
            other.get("description", "")
        )

        other_words = normalize_text(other_text)

        shared = current_words & other_words
        union = current_words | other_words

        similarity = (
            len(shared) / len(union)
            if union else 0
        )

        # Allow slightly lower similarity for explicit follow-ups.
        current_text_lower = current_text.lower()

        follow_up_phrases = (
            "follow up",
            "follow-up",
            "same as",
            "still happening",
            "called again",
            "reported earlier",
        )

        is_follow_up = any(
            phrase in current_text_lower
            for phrase in follow_up_phrases
        )

        threshold = 0.10 if is_follow_up else 0.15

        if similarity < threshold:
            continue

        candidates.append({
    "parent_ticket_id": other["ticket_id"],
    "similarity": round(similarity, 3),
    "shared_terms": sorted(shared),
    "subject": other.get("subject", ""),
    "description": other.get("description", ""),
    "requester_id": other.get("requester_id", ""),
    "site": other.get("site", "")
})

    candidates.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return candidates[:limit]
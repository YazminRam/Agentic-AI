from similar_ticket_engine import (
    load_ticket_history,
    find_similar_tickets,
    normalize_text
)


def test_history_loads():

    history = load_ticket_history()

    assert isinstance(history, list)
    assert len(history) > 0


def test_text_normalization():

    words = normalize_text(
        "The VPN connection is dropping repeatedly"
    )

    assert "vpn" in words

    assert "dropping" in words

    assert "the" not in words


def test_similar_ticket_search():

    ticket = {
        "ticket_id": "TEST-SIMILAR-001",
        "subject": "VPN keeps dropping",
        "description": (
            "VPN disconnects repeatedly "
            "during remote work."
        )
    }

    matches = find_similar_tickets(
        ticket=ticket,
        service_id="SVC-VPN",
        limit=5
    )

    assert isinstance(matches, list)

    assert len(matches) <= 5

    for match in matches:

        assert match["service_id"] == "SVC-VPN"

        assert 0 <= match["similarity_score"] <= 1


def test_historical_ticket_ids_are_valid():

    ticket = {
        "ticket_id": "TEST-HISTORY-001",
        "subject": "VPN keeps dropping",
        "description": "VPN disconnects every few minutes."
    }

    matches = find_similar_tickets(
        ticket=ticket,
        service_id="SVC-VPN",
        limit=5
    )

    for match in matches:

        historical_id = match["ticket_id"]

        assert isinstance(historical_id, str)

        assert historical_id.strip()


def test_similarity_results_are_sorted():

    ticket = {
        "ticket_id": "TEST-SORT-001",
        "subject": "VPN connection issue",
        "description": "VPN disconnects repeatedly."
    }

    matches = find_similar_tickets(
        ticket=ticket,
        service_id="SVC-VPN",
        limit=5
    )

    scores = [
        match["similarity_score"]
        for match in matches
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )
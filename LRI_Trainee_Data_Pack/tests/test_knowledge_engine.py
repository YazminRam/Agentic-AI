import pytest

from knowledge_engine import (
    load_knowledge_base,
    search_knowledge_base
)


def test_knowledge_base_loads():

    articles = load_knowledge_base()

    assert isinstance(articles, list)
    assert len(articles) > 0


def test_vpn_knowledge_search():

    results = search_knowledge_base(
        service_id="SVC-VPN",
        query="VPN disconnecting",
        limit=5
    )

    assert isinstance(results, list)

    for article in results:
        assert article["service_id"] == "SVC-VPN"


def test_restricted_articles_do_not_expose_steps():

    articles = load_knowledge_base()

    restricted_articles = [
        article
        for article in articles
        if (
            article.get("status") != "current"
            or article.get("safe_for_agent_reply") is not True
        )
    ]

    assert len(restricted_articles) > 0

    for article in restricted_articles:

        results = search_knowledge_base(
            service_id=article["service_id"],
            query=(
                article["title"] + " " +
                " ".join(article.get("symptoms", []))
            )
        )

        for result in results:

            if result["kb_id"] == article["kb_id"]:
                assert result["steps"] == []


def test_current_safe_articles_can_return_steps():

    articles = load_knowledge_base()

    safe_articles = [
        article
        for article in articles
        if (
            article.get("status") == "current"
            and article.get("safe_for_agent_reply") is True
            and article.get("steps")
        )
    ]

    assert len(safe_articles) > 0

    article = safe_articles[0]

    results = search_knowledge_base(
        service_id=article["service_id"],
        query=(
            article["title"] + " " +
            " ".join(article.get("symptoms", []))
        ),
        limit=100
    )

    matching = [
        result
        for result in results
        if result["kb_id"] == article["kb_id"]
    ]

    assert matching
    assert matching[0]["steps"]
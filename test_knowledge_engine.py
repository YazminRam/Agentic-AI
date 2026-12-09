import json

from knowledge_engine import search_knowledge_base


results = search_knowledge_base(
    service_id="SVC-VPN",
    query=(
        "VPN keeps dropping every few minutes "
        "and disconnects during month-end work"
    )
)

print("\nKNOWLEDGE BASE SEARCH RESULTS")
print("=============================")

print(json.dumps(results, indent=2))


# Verify safety restrictions
for article in results:

    if (
        article["status"] != "current"
        or not article["safe_for_agent_reply"]
    ):
        assert article["steps"] == [], (
            "Unsafe or outdated article exposed steps"
        )

print("\nKnowledge-base safety checks passed!")

from knowledge_engine import load_knowledge_base


articles = load_knowledge_base()

restricted_articles = [
    article
    for article in articles
    if (
        article.get("status") != "current"
        or article.get("safe_for_agent_reply") is not True
    )
]

print(
    "\nRestricted or outdated articles:",
    len(restricted_articles)
)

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

print("Restricted-content test passed!")
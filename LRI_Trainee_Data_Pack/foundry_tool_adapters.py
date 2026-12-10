# ==========================================
# LRI FOUNDRY TOOL ADAPTERS
# ==========================================

import re
from datetime import datetime, timedelta, timezone

from similar_ticket_engine import load_ticket_history

from knowledge_engine import (
    load_knowledge_base,
    search_knowledge_base
)

from incident_engine import load_incidents


# ==========================================
# KNOWLEDGE BASE ADAPTER
# ==========================================

def search_knowledge_base_adapter(
    query,
    service_id=None,
    top_k=3
):
    """
    Implements the official Foundry KB contract.

    Supports:
    - Required query
    - Optional service_id
    - top_k result limit
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a nonempty string")

    if service_id is not None:
        if not isinstance(service_id, str) or not service_id.strip():
            raise ValueError("Invalid service_id")

    if type(top_k) is not int or not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20")

    # Search the requested service or all services.
    if service_id is None:

        service_ids = {
            article["service_id"]
            for article in load_knowledge_base()
            if article.get("service_id")
        }

    else:
        service_ids = {service_id}

    matches = []

    for current_service in service_ids:

        results = search_knowledge_base(
            service_id=current_service,
            query=query,
            limit=top_k
        )

        matches.extend(results)

    matches.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    # Return only contract-defined fields.
    return [
        {
            "kb_id": item["kb_id"],
            "title": item["title"],
            "score": float(item["match_score"]),
            "safe_for_agent_reply": (
                item["safe_for_agent_reply"]
                and item["status"] == "current"
            ),
            "status": item["status"]
        }
        for item in matches[:top_k]
    ]


# ==========================================
# ACTIVE INCIDENT ADAPTER
# ==========================================

def get_active_incidents_adapter(
    service_id,
    region
):
    """
    Implements the official incident lookup
    contract.

    GLOBAL incidents match every region.
    """

    if not isinstance(service_id, str) or not service_id.strip():
        raise ValueError("service_id is required")

    if not isinstance(region, str) or not region.strip():
        raise ValueError("region is required")

    active_statuses = {
        "open",
        "investigating",
        "identified",
        "monitoring"
    }

    matches = []

    for incident in load_incidents():

        if incident.get("service_id") != service_id:
            continue

        status = str(
            incident.get("status", "")
        ).strip().lower()

        if status not in active_statuses:
            continue

        incident_region = str(
            incident.get("region", "")
        ).strip().upper()

        requested_region = region.strip().upper()

        if incident_region not in (
            requested_region,
            "GLOBAL"
        ):
            continue

        matches.append({
            "incident_id": incident["incident_id"],
            "title": incident["title"],
            "status": incident["status"],
            "priority": incident["priority"],
            "workaround_kb_id": (
                incident.get("workaround_kb_id") or ""
            )
        })

    return matches

# ==========================================
# HISTORICAL TICKET SEARCH ADAPTER
# ==========================================

def find_similar_tickets_adapter(
    query,
    lookback_days=90,
    top_k=5
):
    """
    Search historical tickets using the
    official Foundry tool interface.

    Returns relevant historical records
    within the requested lookback period.
    """

    # ======================================
    # VALIDATE INPUTS
    # ======================================

    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a nonempty string")

    if (
        type(lookback_days) is not int
        or lookback_days < 1
    ):
        raise ValueError(
            "lookback_days must be a positive integer"
        )

    if (
        type(top_k) is not int
        or not 1 <= top_k <= 20
    ):
        raise ValueError(
            "top_k must be between 1 and 20"
        )

    # ======================================
    # PREPARE SEARCH
    # ======================================

    history = load_ticket_history()

    now = datetime.now(timezone.utc)

    cutoff = now - timedelta(
        days=lookback_days
    )

    stopwords = {
        "the", "and", "for", "with",
        "from", "this", "that", "have",
        "been", "since", "every",
        "today", "yesterday", "please",
        "help", "issue", "problem"
    }

    def tokenize(text):

        return {
            word
            for word in re.findall(
                r"[a-z0-9]+",
                str(text or "").lower()
            )
            if len(word) > 2
            and word not in stopwords
        }

    query_words = tokenize(query)

    matches = []

    # ======================================
    # SEARCH HISTORICAL RECORDS
    # ======================================

    for ticket in history:

        historical_id = ticket.get("history_id")

        if not historical_id:
            continue

        created = ticket.get("created_utc")

        if not created:
            continue

        try:

            created_date = datetime.fromisoformat(
                created.replace("Z", "+00:00")
            )

        except ValueError:
            continue

        if created_date.tzinfo is None:
            created_date = created_date.replace(
                tzinfo=timezone.utc
            )

        # Honor the requested lookback period
        if not cutoff <= created_date <= now:
            continue

        historical_text = (
            str(ticket.get("subject", "")) + " " +
            str(ticket.get("description", ""))
        )

        historical_words = tokenize(
            historical_text
        )

        shared_words = (
            query_words & historical_words
        )

        if not shared_words:
            continue

        union_words = (
            query_words | historical_words
        )

        similarity = (
            len(shared_words) / len(union_words)
            if union_words else 0
        )

        matches.append({
            "ref_id": historical_id,
            "similarity": round(
                similarity, 3
            ),
            "final_resolver_group_id": (
                ticket.get(
                    "final_resolver_group_id"
                )
            ),
            "resolution_summary": (
                ticket.get(
                    "resolution_summary", ""
                )
            )
        })

    # ======================================
    # SORT AND RETURN
    # ======================================

    matches.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return matches[:top_k]
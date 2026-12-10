import pytest

from foundry_tool_adapters import (
    search_knowledge_base_adapter,
    get_active_incidents_adapter
)

from foundry_tool_adapters import (
    find_similar_tickets_adapter
)

def test_kb_adapter_returns_contract_fields():

    results = search_knowledge_base_adapter(
        query="VPN disconnecting",
        service_id="SVC-VPN",
        top_k=3
    )

    assert isinstance(results, list)
    assert len(results) <= 3

    required = {
        "kb_id",
        "title",
        "score",
        "safe_for_agent_reply",
        "status"
    }

    for result in results:
        assert required <= result.keys()


def test_kb_adapter_supports_unknown_service():

    results = search_knowledge_base_adapter(
        query="VPN disconnecting",
        service_id=None,
        top_k=3
    )

    assert isinstance(results, list)
    assert len(results) <= 3


def test_kb_adapter_rejects_invalid_query():

    with pytest.raises(ValueError):
        search_knowledge_base_adapter(
            query="",
            top_k=3
        )


def test_incident_adapter_returns_contract_fields():

    results = get_active_incidents_adapter(
        service_id="SVC-VPN",
        region="EMEA"
    )

    assert isinstance(results, list)

    required = {
        "incident_id",
        "title",
        "status",
        "priority",
        "workaround_kb_id"
    }

    for result in results:
        assert required <= result.keys()


def test_incident_adapter_rejects_invalid_service():

    with pytest.raises(ValueError):
        get_active_incidents_adapter(
            service_id="",
            region="EMEA"
        )

def test_history_adapter_returns_contract_fields():

    results = find_similar_tickets_adapter(
        query="VPN disconnecting",
        lookback_days=365,
        top_k=5
    )

    assert isinstance(results, list)

    required = {
        "ref_id",
        "similarity",
        "final_resolver_group_id",
        "resolution_summary"
    }

    for result in results:

        assert required <= result.keys()

        assert isinstance(
            result["ref_id"],
            str
        )

        assert 0 <= result["similarity"] <= 1


def test_history_adapter_respects_top_k():

    results = find_similar_tickets_adapter(
        query="VPN connection",
        lookback_days=365,
        top_k=2
    )

    assert len(results) <= 2


def test_history_adapter_rejects_invalid_query():

    with pytest.raises(ValueError):

        find_similar_tickets_adapter(
            query="",
            lookback_days=90,
            top_k=5
        )


def test_history_adapter_rejects_invalid_lookback():

    with pytest.raises(ValueError):

        find_similar_tickets_adapter(
            query="VPN",
            lookback_days=0,
            top_k=5
        )
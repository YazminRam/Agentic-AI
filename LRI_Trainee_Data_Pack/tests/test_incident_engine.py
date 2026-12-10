import pytest

from incident_engine import (
    load_incidents,
    find_related_incidents,
    normalize_site,
    symptom_tokens
)


def test_incidents_load():

    incidents = load_incidents()

    assert isinstance(incidents, list)
    assert len(incidents) > 0


def test_site_normalization():

    assert normalize_site("Frankfurt Office") == "frankfurt"

    assert normalize_site("Frankfurt") == "frankfurt"


def test_symptom_normalization():

    words = symptom_tokens(
        "VPN keeps dropping and disconnecting"
    )

    assert "vpn" in words
    assert "drop" in words


def test_related_vpn_incident():

    ticket = {
        "ticket_id": "TEST-VPN-001",
        "subject": "VPN keeps dropping",
        "description": (
            "VPN disconnects every few minutes "
            "while working remotely."
        )
    }

    employee = {
        "employee_id": "TEST-EMP-001",
        "site": "Frankfurt Office",
        "region": "EMEA"
    }

    matches = find_related_incidents(
        ticket=ticket,
        employee=employee,
        service_id="SVC-VPN"
    )

    assert isinstance(matches, list)

    incident_ids = [
        match["incident_id"]
        for match in matches
    ]

    assert "INC-9001" in incident_ids


def test_unrelated_service_does_not_match():

    ticket = {
        "ticket_id": "TEST-UNRELATED-001",
        "subject": "VPN connection problem",
        "description": "VPN disconnects repeatedly."
    }

    employee = {
        "site": "Frankfurt Office",
        "region": "EMEA"
    }

    matches = find_related_incidents(
        ticket=ticket,
        employee=employee,
        service_id="SVC-UNKNOWN"
    )

    assert matches == []


def test_incident_matches_require_verification():

    ticket = {
        "ticket_id": "TEST-VPN-002",
        "subject": "VPN disconnects",
        "description": "Repeated VPN connection drops."
    }

    employee = {
        "site": "Frankfurt Office",
        "region": "EMEA"
    }

    matches = find_related_incidents(
        ticket=ticket,
        employee=employee,
        service_id="SVC-VPN"
    )

    for match in matches:

        assert match["requires_verification"] is True

        assert 0 <= match["confidence"] <= 1

        assert isinstance(match["evidence"], list)

        assert isinstance(match["conflicts"], list)

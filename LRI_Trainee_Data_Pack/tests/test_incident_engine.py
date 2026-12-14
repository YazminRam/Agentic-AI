import pytest

from incident_engine import (
    load_incidents,
    find_related_incidents,
    normalize_site,
    symptom_tokens
)

from incident_engine import get_affected_location

from incident_engine import match_incident


def test_global_incident_covers_regional_ticket():

    ticket = {
        "subject": "LedgerOne posting slow",
        "description": "Journal posting extremely slow",
        "site": "Columbus HQ"
    }

    employee = {
        "region": "NA",
        "site": "Columbus HQ"
    }

    incident = {
        "incident_id": "INC-9002",
        "service_id": "SVC-ERP",
        "region": "GLOBAL",
        "title": "Month-end posting slowness",
        "description": "Journal posting slow globally",
        "status": "identified",
        "affected_sites": ["ALL"]
    }

    result = match_incident(
        ticket=ticket,
        employee=employee,
        service_id="SVC-ERP",
        incident=incident
    )

    assert result is not None
    assert result["conflicts"] == []

    assert (
        "Global incident covers ticket region"
        in result["evidence"]
    )


def test_global_incident_does_not_override_service_mismatch():

    ticket = {
        "subject": "VPN disconnecting",
        "description": "VPN drops repeatedly",
        "site": "Columbus HQ"
    }

    employee = {
        "region": "NA",
        "site": "Columbus HQ"
    }

    incident = {
        "incident_id": "INC-9002",
        "service_id": "SVC-ERP",
        "region": "GLOBAL",
        "title": "Month-end posting slowness",
        "description": "Journal posting slow globally",
        "status": "identified",
        "affected_sites": ["ALL"]
    }

    result = match_incident(
        ticket=ticket,
        employee=employee,
        service_id="SVC-VPN",
        incident=incident
    )

    assert result is None


def test_monitoring_alert_uses_affected_region():

    ticket = {
        "subject": "[MAJOR] VPN gateway alert",
        "description": (
            "ALERT source=netmon "
            "region=EMEA "
            "metric=tunnel_drop_rate"
        ),
        "site": "Frankfurt Office"
    }

    employee = {
        "region": "NA",
        "site": "Columbus HQ"
    }

    result = get_affected_location(ticket, employee)

    assert result["region"] == "EMEA"
    assert result["site"] == "Frankfurt Office"


def test_normal_ticket_uses_employee_region():

    ticket = {
        "subject": "VPN disconnecting",
        "description": "Connection keeps dropping",
        "site": "Frankfurt Office"
    }

    employee = {
        "region": "EMEA",
        "site": "Frankfurt Office"
    }

    result = get_affected_location(ticket, employee)

    assert result["region"] == "EMEA"
    assert result["site"] == "Frankfurt Office"


def test_unknown_alert_region_falls_back_safely():

    ticket = {
        "subject": "Monitoring alert",
        "description": (
            "ALERT source=netmon "
            "region=UNKNOWN"
        ),
        "site": ""
    }

    employee = {
        "region": "NA",
        "site": "Columbus HQ"
    }

    result = get_affected_location(ticket, employee)

    assert result["region"] == "NA"
    assert result["site"] == "Columbus HQ"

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
        
def test_incident_candidate_contains_original_evidence():

    from incident_engine import match_incident

    ticket = {
        "subject": "VPN gateway tunnel drops",
        "description": (
            "ALERT source=netmon "
            "host=vpn-gw-fra-01 "
            "region=EMEA "
            "metric=tunnel_drop_rate"
        ),
        "site": "Frankfurt Office"
    }

    employee = {
        "region": "NA",
        "site": "Columbus HQ"
    }

    incident = {
        "incident_id": "INC-9001",
        "service_id": "SVC-VPN",
        "region": "EMEA",
        "title": "Frankfurt VPN gateway degraded",
        "description": (
            "vpn-gw-fra-01 is dropping tunnels intermittently"
        ),
        "status": "investigating",
        "priority": "P2",
        "started_utc": "2026-11-30T07:40:00Z",
        "affected_sites": ["Frankfurt Office"],
        "workaround_kb_id": "KB-0004"
    }

    result = match_incident(
        ticket=ticket,
        employee=employee,
        service_id="SVC-VPN",
        incident=incident
    )

    assert result is not None
    assert result["incident_id"] == "INC-9001"
    assert "vpn-gw-fra-01" in result["description"]
    assert result["region"] == "EMEA"
    assert result["conflicts"] == []

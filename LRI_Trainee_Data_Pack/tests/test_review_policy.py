from agent import check_human_review
from agent import (
    determine_resolver_group,
    detect_conflicting_evidence
)
from agent import detect_deadline_conflict


EMPLOYEE = {
    "vip_flag": False,
    "board_flag": False
}

def test_conflicting_deadlines_detected():

    ticket = {
        "subject": "Month-end close deadline 5pm",
        "description": (
            "Plant close deadline is 11:00 ET today."
        )
    }

    assert detect_deadline_conflict(ticket) is True


def test_different_milestones_not_conflicting():

    ticket = {
        "subject": "Meeting starts at 9am",
        "description": (
            "Report is due at 12pm."
        )
    }

    assert detect_deadline_conflict(ticket) is False


def test_single_deadline_not_conflicting():

    ticket = {
        "subject": "Close deadline 5pm",
        "description": (
            "Journal posting is blocked."
        )
    }

    assert detect_deadline_conflict(ticket) is False

def test_p2_requires_human_review():
    result = check_human_review(
        priority="P2",
        category="Application",
        subcategory="performance",
        service_id="SVC-FIELD",
        employee=EMPLOYEE,
        confidence=0.95
    )

    assert result["mandatory_review"] is True
    assert "p1_p2" in result["review_reasons"]


def test_conflicting_evidence_requires_review():
    result = check_human_review(
        priority="P3",
        category="Application",
        subcategory="performance",
        service_id="SVC-ERP",
        employee=EMPLOYEE,
        confidence=0.95,
        conflicting_evidence=True
        )

    assert result["mandatory_review"] is True
    assert "conflicting_evidence" in result["review_reasons"]

def test_site_mismatch_detection():

    ticket = {
        "site": "Shanghai Plant 22"
    }

    employee = {
        "site": "Lyon Plant 7"
    }

    ticket_site = ticket["site"].strip().casefold()
    employee_site = employee["site"].strip().casefold()

    site_mismatch = ticket_site != employee_site

    assert site_mismatch is True

def test_identity_site_conflict():
 
    ticket = {
        "site": "Shanghai Plant 22"
    }
 
    employee = {
        "employee_id": "E10069",
        "site": "Lyon Plant 7"
    }
 
    classification = {
        "subcategory": "mfa_issue"
    }
 
    service = {
        "service_id": "SVC-IAM"
    }
 
    site_mismatch = (
        ticket["site"].casefold()
        != employee["site"].casefold()
    )
 
    identity_sensitive = (
        service["service_id"] == "SVC-IAM"
        and classification["subcategory"] == "mfa_issue"
    )
 
    assert site_mismatch and identity_sensitive

def test_routine_how_to_routes_to_service_desk():

    result = determine_resolver_group(
        category="Service Request",
        subcategory="how_to",
        service={
            "default_resolver_group_id": "RG-ERP"
        },
        employee={
            "vip_flag": False,
            "board_flag": False
        }
    )

    assert result == "RG-SD-L1"


def test_weak_incident_conflict_does_not_require_review():

    result = detect_conflicting_evidence(
        ticket={
            "site": "Columbus HQ"
        },
        employee={
            "employee_id": "E10031",
            "site": "Columbus HQ"
        },
        service={
            "service_id": "SVC-ERP"
        },
        subcategory="how_to",
        incident_matches=[
            {
                "incident_id": "INC-9002",
                "match_status": "weak_candidate",
                "conflicts": ["Region mismatch"]
            }
        ]
    )

    assert result is False


def test_mfa_site_conflict_requires_review():

    result = detect_conflicting_evidence(
        ticket={
            "site": "Shanghai Plant 22"
        },
        employee={
            "employee_id": "E10069",
            "site": "Lyon Plant 7"
        },
        service={
            "service_id": "SVC-IAM"
        },
        subcategory="mfa_issue"
    )

    assert result is True

def test_mobile_device_setup_routes_to_euc():

    result = determine_resolver_group(
        category="Service Request",
        subcategory="how_to",
        service={
            "service_id": "SVC-MOBILE",
            "default_resolver_group_id": "RG-EUC"
        },
        employee={
            "vip_flag": False,
            "board_flag": False
        }
    )

    assert result == "RG-EUC"
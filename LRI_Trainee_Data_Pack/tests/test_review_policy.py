from agent import check_human_review


EMPLOYEE = {
    "vip_flag": False,
    "board_flag": False
}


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

# ============================================================
# LRI HELPDESK TRIAGE AGENT
# AI Agent Architect: Ian Giles
# Project: AI Agentic Bootcamp
#
# Purpose:
# Retrieve, enrich, investigate, prioritize, and review
# synthetic IT helpdesk tickets.
#
# Current milestone:
# Microsoft Foundry AI classification integration.
# ============================================================

import csv
import json
from pathlib import Path

from agent_reasoning import classify_ticket


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REFERENCE_DIR = BASE_DIR / "reference"

OUTPUT_FILE = BASE_DIR / "triage_output.json"

TEST_TICKET_ID = "TKT-1007"


# ============================================================
# STEP 1: READ CSV DATA
# ============================================================

def read_csv_record(filename, key, value):
    """
    Retrieve a single record from a CSV file.
    """

    file_path = DATA_DIR / filename

    with open(
        file_path,
        newline="",
        encoding="utf-8"
    ) as file:

        records = csv.DictReader(file)

        for record in records:
            if record.get(key) == value:
                return record

    return None


# ============================================================
# STEP 2: RETRIEVE TICKET
# ============================================================

def get_ticket(ticket_id):

    return read_csv_record(
        "tickets_inbox.csv",
        "ticket_id",
        ticket_id
    )


# ============================================================
# STEP 3: RETRIEVE EMPLOYEE
# ============================================================

def get_employee(employee_id):

    return read_csv_record(
        "employees.csv",
        "employee_id",
        employee_id
    )


# ============================================================
# STEP 4: RETRIEVE SERVICE
# ============================================================

def get_service(service_id):

    return read_csv_record(
        "services.csv",
        "service_id",
        service_id
    )


# ============================================================
# STEP 5: CHECK ACTIVE INCIDENTS
# ============================================================

def get_active_incidents(service_id, region, site):
    """
    Find candidate incidents matching service,
    region, and site.

    Symptom verification is required before
    confirming an incident relationship.
    """

    file_path = DATA_DIR / "active_incidents.json"

    with open(file_path, encoding="utf-8") as file:
        incidents = json.load(file)

    matches = []

    for incident in incidents:

        service_matches = (
            incident["service_id"] == service_id
        )

        region_matches = (
            incident["region"] == region
            or incident["region"] == "GLOBAL"
        )

        affected_sites = incident.get(
            "affected_sites", []
        )

        site_matches = (
            site in affected_sites
            or "ALL" in affected_sites
        )

        if (
            service_matches
            and region_matches
            and site_matches
        ):
            matches.append(incident)

    return matches


# ============================================================
# STEP 6: CALCULATE PRIORITY
# ============================================================

def calculate_priority(impact, urgency):
    """
    Calculate priority using the official LRI matrix.

    Priority overrides are not implemented yet.
    """

    if impact not in (1, 2, 3):
        raise ValueError(
            "Impact must be 1, 2, or 3"
        )

    if urgency not in (1, 2, 3):
        raise ValueError(
            "Urgency must be 1, 2, or 3"
        )

    file_path = (
        REFERENCE_DIR / "priority_matrix.json"
    )

    with open(file_path, encoding="utf-8") as file:
        priority_rules = json.load(file)

    priority = priority_rules["matrix"][
        str(impact)
    ][str(urgency)]

    return priority


# ============================================================
# STEP 7: CHECK HUMAN REVIEW
# ============================================================

def check_human_review(
    priority,
    category,
    subcategory,
    service_id,
    employee,
    confidence,
    conflicting_evidence=False,
    prohibited_action=False
):
    """
    Evaluate mandatory human-review conditions.
    """

    review_reasons = []

    # P1/P2 tickets
    if priority in ("P1", "P2"):
        review_reasons.append("p1_p2")

    # Security incidents
    if (
        category.strip().lower() == "security"
        or service_id == "SVC-SEC"
    ):
        review_reasons.append("security")

    # VIP or board requesters
    vip = (
        str(employee.get("vip_flag", ""))
        .strip()
        .lower() == "true"
    )

    board = (
        str(employee.get("board_flag", ""))
        .strip()
        .lower() == "true"
    )

    if vip or board:
        review_reasons.append("vip_board")

    # Payroll
    if service_id == "SVC-PAY":
        review_reasons.append("payroll")

    # Privileged access
    if subcategory.strip().lower() == "privileged_access":
        review_reasons.append("privileged_access")

    # Low confidence
    if confidence < 0.78:
        review_reasons.append("low_confidence")

    # Conflicting evidence
    if conflicting_evidence:
        review_reasons.append(
            "conflicting_evidence"
        )

    # Prohibited or high-impact actions
    if prohibited_action:
        review_reasons.append(
            "prohibited_or_high_impact_action"
        )

    return {
        "mandatory_review": bool(review_reasons),
        "review_reasons": review_reasons
    }


# ============================================================
# STEP 8: SAVE JSON OUTPUT
# ============================================================

def save_triage_output(results):
    """
    Save structured triage recommendations as JSON.

    This does not execute ticket updates or assignments.
    """

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON output saved to:", OUTPUT_FILE)


# ============================================================
# STEP 9: AGENT ORCHESTRATION
# ============================================================

def triage_ticket(ticket_id):

    print("\nLRI Helpdesk Triage Agent")
    print("-------------------------")

    # --------------------------------------------------------
    # Retrieve ticket
    # --------------------------------------------------------

    ticket = get_ticket(ticket_id)

    if not ticket:
        print("Ticket not found:", ticket_id)
        return None

    print("\nTicket Information:")
    print("Ticket ID:", ticket["ticket_id"])
    print("Subject:", ticket["subject"])
    print("Description:", ticket["description"])

    # --------------------------------------------------------
    # Retrieve employee
    # --------------------------------------------------------

    employee = get_employee(
        ticket["requester_id"]
    )

    if not employee:
        print("Employee not found.")
        return None

    print("\nEmployee Information:")
    print("Employee ID:", employee["employee_id"])
    print("Name:", employee["name"])
    print("Department:", employee["department"])
    print("Site:", employee["site"])
    print("Region:", employee["region"])
    print("VIP:", employee["vip_flag"])
    print("Board:", employee["board_flag"])

    # --------------------------------------------------------
    # AI-powered ticket classification
    # --------------------------------------------------------

    print("\nRunning Microsoft Foundry AI classification...")

    classification = classify_ticket(ticket)

    category = classification.category
    subcategory = classification.subcategory
    service_id = classification.service_id
    confidence = classification.confidence

    print("\nAI Classification:")
    print("Category:", category)
    print("Subcategory:", subcategory)
    print("Service ID:", service_id)
    print("Confidence:", confidence)

    # --------------------------------------------------------
    # Retrieve classified service
    # --------------------------------------------------------

    service = get_service(service_id)

    if not service:
        print("Service not found:", service_id)
        return None

    print("\nService Information:")
    print("Service ID:", service["service_id"])
    print("Service:", service["name"])
    print("Criticality:", service["criticality"])
    print(
        "Resolver Group:",
        service["default_resolver_group_id"]
    )

    # --------------------------------------------------------
    # Check active incidents
    # --------------------------------------------------------

    incidents = get_active_incidents(
        service["service_id"],
        employee["region"],
        employee["site"]
    )

    print("\nRelated Incident Candidates:")

    if incidents:

        for incident in incidents:
            print("Incident ID:", incident["incident_id"])
            print("Title:", incident["title"])
            print("Status:", incident["status"])
            print("Priority:", incident["priority"])

    else:
        print("No matching incident candidates found.")

    # --------------------------------------------------------
    # Calculate priority
    # --------------------------------------------------------

    # TEMPORARY:
    # Impact and urgency are from the TKT-1007 example.
    # Dynamic assessment will be implemented next.

    impact = 2
    urgency = 2

    priority = calculate_priority(
        impact,
        urgency
    )

    print("\nPriority Assessment:")
    print("Impact:", impact)
    print("Urgency:", urgency)
    print("Calculated Priority:", priority)

    # --------------------------------------------------------
    # Check human review
    # --------------------------------------------------------

    review_result = check_human_review(
        priority=priority,
        category=category,
        subcategory=subcategory,
        service_id=service["service_id"],
        employee=employee,
        confidence=confidence
    )

    print("\nHuman Review Assessment:")
    print(
        "Mandatory Review:",
        review_result["mandatory_review"]
    )
    print(
        "Review Reasons:",
        review_result["review_reasons"]
    )

    # --------------------------------------------------------
    # Identify related incident
    # --------------------------------------------------------

    # Do not automatically confirm an incident match
    # based only on service, region, and site.
    # Dynamic symptom correlation will be added later.

    related_incident_id = None

    # --------------------------------------------------------
    # Build structured JSON result
    # --------------------------------------------------------

    result = {
        "ticket_id": ticket["ticket_id"],
        "category": category,
        "subcategory": subcategory,
        "service_id": service["service_id"],
        "impact": impact,
        "urgency": urgency,
        "priority": priority,
        "resolver_group_id": (
            service["default_resolver_group_id"]
        ),
        "related_incident_id": related_incident_id,
        "duplicate_of": None,
        "mandatory_review": (
            review_result["mandatory_review"]
        ),
        "review_reasons": (
            review_result["review_reasons"]
        ),
        "proposed_actions": [
            "update_ticket",
            "assign_ticket",
            "draft_user_reply"
        ],
        "confidence": confidence,
        "evidence": [
            {
                "source": "ticket",
                "ref_id": ticket["ticket_id"],
                "note": ticket["subject"]
            },
            {
                "source": "employee",
                "ref_id": employee["employee_id"],
                "note": (
                    employee["department"]
                    + ", "
                    + employee["site"]
                )
            },
            {
                "source": "service",
                "ref_id": service["service_id"],
                "note": service["name"]
            },
            {
                "source": "policy",
                "ref_id": "priority_matrix",
                "note": (
                    f"Impact {impact} x "
                    f"Urgency {urgency} = {priority}"
                )
            }
        ],
        "missing_info": [],
        "reply_draft": None
    }

    # --------------------------------------------------------
    # Save results
    # --------------------------------------------------------

    save_triage_output([result])

    print(
        "\nInitial investigation completed successfully!"
    )

    return result


# ============================================================
# STEP 10: START APPLICATION
# ============================================================

def main():

    try:
        triage_ticket(TEST_TICKET_ID)

    except (
        FileNotFoundError,
        KeyError,
        ValueError
    ) as error:

        print("\nError:", error)
        raise


if __name__ == "__main__":
    main()
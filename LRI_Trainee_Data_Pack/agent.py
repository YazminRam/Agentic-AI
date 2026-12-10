# ============================================================
# LRI HELPDESK TRIAGE AGENT
# AI Agent Architect: Ian Giles
# Project: AI Agentic Bootcamp
#
# Purpose:
# Retrieve, enrich, investigate, prioritize, and review
# synthetic IT helpdesk tickets.
# ============================================================
import uuid

from foundry_tool_dispatcher import submit_validated_approval

import csv
import json
import re
import sys
from pathlib import Path

from agent_reasoning import (
    classify_ticket,
    assess_impact_urgency,
    correlate_incidents
)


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
# APPLY PRIORITY OVERRIDES
# ============================================================

def apply_priority_overrides(
    priority,
    confirmed_triggers
):
    """
    Apply confirmed LRI priority overrides.

    Overrides can only increase priority.
    Unconfirmed triggers must go to human review.
    """

    priority_rank = {
        "P1": 1,
        "P2": 2,
        "P3": 3,
        "P4": 4
    }

    override_targets = {
        "plant_production_line_stopped": "P1",
        "security_confirmed_exposure_malware_or_lost_device": "P2",
        "payroll_run_at_risk": "P2"
    }

    if priority not in priority_rank:
        raise ValueError("Unknown priority")

    if not isinstance(confirmed_triggers, list):
        raise ValueError("Triggers must be a list")

    final_priority = priority
    applied_overrides = []

    for trigger in confirmed_triggers:

        if trigger not in override_targets:
            raise ValueError(
                f"Unknown priority override: {trigger}"
            )

        target_priority = override_targets[trigger]

        if (
            priority_rank[target_priority]
            < priority_rank[final_priority]
        ):
            final_priority = target_priority
            applied_overrides.append(trigger)

    return {
        "priority": final_priority,
        "applied_overrides": applied_overrides
    }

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
    # AI-powered incident correlation
    # --------------------------------------------------------

    print("\nRunning AI incident correlation...")

    correlation = correlate_incidents(
        ticket,
        incidents
    )

    print("\nIncident Correlation Assessment:")
    print(
        "Suggested Incident:",
        correlation["related_incident_id"]
    )
    print("Confidence:", correlation["confidence"])
    print("Reason:", correlation["reason"])
    print("Needs Review:", correlation["needs_review"])


    # --------------------------------------------------------
    # Calculate priority
    # --------------------------------------------------------

    # TEMPORARY:
    # Impact and urgency are from the TKT-1007 example.
    # Dynamic assessment will be implemented next.

     # --------------------------------------------------------
    # AI-powered impact and urgency assessment
    # --------------------------------------------------------

    print("\nRunning AI impact and urgency assessment...")

    assessment = assess_impact_urgency(
        ticket,
        employee,
        service,
        incidents
    )
    if assessment is None:
        raise ValueError(
            "AI impact and urgency assessment returned no result. "
            "Check assess_impact_urgency() in agent_reasoning.py."
        )

    impact = assessment["impact"]
    urgency = assessment["urgency"]

    priority = calculate_priority(
        impact,
        urgency
    )
# Apply confirmed priority overrides
    # No triggers are confirmed yet for this ticket.

       # --------------------------------------------------------
    # Detect evidence-supported priority override triggers
    # --------------------------------------------------------

    confirmed_triggers = []

    ticket_text = (
        ticket["subject"] + " " + ticket["description"]
    ).lower()

    service_id = service["service_id"]

    # --------------------------------------------------------
    # 1. PAYROLL RUN AT RISK
    # --------------------------------------------------------

    payroll_failure = any(
        phrase in ticket_text
        for phrase in [
            "fails validation",
            "failing validation",
            "validation failure",
            "payroll run blocked",
            "payroll processing stopped"
        ]
    )

    payroll_risk = any(
        phrase in ticket_text
        for phrase in [
            "paid late",
            "payroll run at risk",
            "payroll deadline missed"
        ]
    )

    if (
        service_id == "SVC-PAY"
        and payroll_failure
        and payroll_risk
    ):
        confirmed_triggers.append(
            "payroll_run_at_risk"
        )

    # --------------------------------------------------------
    # 2. PLANT PRODUCTION LINE STOPPED
    # --------------------------------------------------------


    production_patterns = [
        r"production line stopped",
        r"line is down",
        r"production halted",
        r"assembly line stopped",
        r"line cannot run",
        r"line \d+ is stopped",
        r"line \d+ stopped",
        r"line \d+ is down"
    ]

    production_stopped = any(
        re.search(pattern, ticket_text)
        for pattern in production_patterns
    )

    if (
        service_id == "SVC-MES"
        and production_stopped
    ):
        confirmed_triggers.append(
            "plant_production_line_stopped"
        )

    # --------------------------------------------------------
    # 3. SECURITY EXPOSURE, MALWARE, OR LOST DEVICE
    # --------------------------------------------------------

    confirmed_security_issue = any(
        phrase in ticket_text
        for phrase in [
            "confirmed malware",
            "malware detected",
            "confirmed data exposure",
            "data was exposed",
            "device was stolen",
            "lost company laptop",
            "lost company phone"
        ]
    )
# Detect potential credential exposure from phishing

    credential_submission = (
        "clicked" in ticket_text
        and any(
            phrase in ticket_text
            for phrase in [
                "entered my username and password",
                "entered my password",
                "submitted my credentials",
                "typed my password"
            ]
        )
    )

    if credential_submission and service_id == "SVC-SEC":
        print(
            "Potential credential exposure detected. "
            "Security confirmation required."
        )

    if (
        service_id == "SVC-SEC"
        and confirmed_security_issue
    ):
        confirmed_triggers.append(
            "security_confirmed_exposure_malware_or_lost_device"
        )

    # --------------------------------------------------------
    # Apply official LRI priority overrides
    # --------------------------------------------------------

    print("Detected Override Triggers:", confirmed_triggers)

    override_result = apply_priority_overrides(
        priority,
        confirmed_triggers
    )

    priority = override_result["priority"]

    print("Applied Overrides:", override_result["applied_overrides"])
    print("\nAI Impact and Urgency Assessment:")
    print("Impact:", impact)
    print("Impact Reason:", assessment["impact_reason"])
    print("Urgency:", urgency)
    print("Urgency Reason:", assessment["urgency_reason"])
    print("Calculated Priority:", priority)
    print("Missing Information:", assessment["missing_info"])
    print("Needs Review:", assessment["needs_review"])

    print("\nPriority Assessment:")
    print("Impact:", impact)
    print("Urgency:", urgency)
    print("Calculated Priority:", priority)

    # --------------------------------------------------------
    # Check human review
    # --------------------------------------------------------

    # Detect prohibited action requests
    prohibited_phrases = [
        "reset password",
        "grant admin access",
        "grant privileged access",
        "wipe device",
        "change payroll",
        "change plant controls"
    ]

    ticket_text = (
        ticket["subject"] + " " + ticket["description"]
    ).lower()

    prohibited_action = any(
        phrase in ticket_text
        for phrase in prohibited_phrases
    )

    # Conflicting evidence requires actual contradictory information.
    # We have not implemented that verification yet.
    conflicting_evidence = False

    # Evaluate human review requirements
    review_result = check_human_review(
        priority=priority,
        category=category,
        subcategory=subcategory,
        service_id=service["service_id"],
        employee=employee,
        confidence=confidence,
        conflicting_evidence=conflicting_evidence,
        prohibited_action=prohibited_action
    )
    # --------------------------------------------------------
    # AI assessment uncertainty
    # --------------------------------------------------------

    if assessment["needs_review"]:
        review_result["mandatory_review"] = True


    # --------------------------------------------------------
    # Incident correlation uncertainty
    # --------------------------------------------------------

    if correlation["needs_review"]:
        review_result["mandatory_review"] = True
            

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
    # Submit mandatory human approval
    # --------------------------------------------------------

    if review_result["mandatory_review"]:

        print("\nHuman approval required.")

        review_reasons = review_result["review_reasons"]

        if not review_reasons:
            raise ValueError(
                "Mandatory review requires a valid review reason."
            )

        run_id = str(uuid.uuid4())

        proposed_action = {
            "action": "assign_ticket",
            "resolver_group_id": service[
                "default_resolver_group_id"
            ]
        }

        approval_result = submit_validated_approval(
            ticket_id=ticket["ticket_id"],
            proposed_action=proposed_action,
            review_reasons=review_reasons,
            run_id=run_id,
            mandatory_review=True
        )

        if (
            not approval_result.get("ok")
            or approval_result.get("status") != "pending"
        ):
            raise RuntimeError(
                "Approval submission failed. "
                "Assignment must remain blocked."
            )

        print("Approval ID:", approval_result["approval_id"])
        print("Approval Status:", approval_result["status"])
        print("Assignment: Waiting for human approval")

    else:

        print("\nNo mandatory human approval required.")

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
# Record potential credential exposure

    security_evidence = []

    if service_id == "SVC-SEC" and credential_submission:
        security_evidence.append({
            "source": "ticket",
            "ref_id": ticket["ticket_id"],
            "note": (
                "Requester reported submitting credentials "
                "after clicking a suspicious link. "
                "Potential credential exposure; security "
                "verification required."
            )
        })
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
             ,
            {
                "source": "policy",
                "ref_id": "impact_assessment",
                "note": assessment["impact_reason"]
            },
            {
                "source": "policy",
                "ref_id": "urgency_assessment",
                "note": assessment["urgency_reason"]
            },
            {
                    "source": "policy",
                "ref_id": "priority_overrides",
                "note": (
                    "Detected override triggers: "
                    + (
                        ", ".join(confirmed_triggers)
                        if confirmed_triggers
                        else "none"
                    )
                    + ". Applied priority increases: "
                    + (
                        ", ".join(override_result["applied_overrides"])
                        if override_result["applied_overrides"]
                        else "none"
                    )
                    + f". Final priority: {priority}."
                )
            },
            {
                "source": "incident",
                "ref_id": (
                    correlation["related_incident_id"]
                    or "unconfirmed"
                ),
                "note": correlation["reason"]
            }
        ] + security_evidence,
        "missing_info": assessment["missing_info"],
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

    ticket_id = (
        sys.argv[1]
        if len(sys.argv) > 1
        else TEST_TICKET_ID
    )

    try:
        triage_ticket(ticket_id)

    except (
        FileNotFoundError,
        KeyError,
        ValueError
    ) as error:

        print("\nError:", error)
        raise


if __name__ == "__main__":
    main()
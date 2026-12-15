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
from unittest import result
import uuid
import re

from agent_reasoning import classify_ticket, correlate_incidents, validate_duplicate
from agent_tools import (get_employee_context,
                        log_agent_action,
                        submit_for_approval,
                        reset_test_approval_queue)
from impact_urgency import assess_impact_urgency
from priority_engine import calculate_ticket_priority
from incident_engine import find_related_incidents
from knowledge_engine import search_knowledge_base
from similar_ticket_engine import find_similar_tickets, find_current_duplicates
from email_service import EmailService



# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REFERENCE_DIR = BASE_DIR / "reference"

OUTPUT_FILE = BASE_DIR / "triage_output.json"

TEST_TICKET_ID = "TKT-1007"

def is_true(value):
    return str(value).strip().lower() == "true"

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
    """
    Retrieve employee information
    from the SQLite database.
    """

    employee = get_employee_context(employee_id)

    if not employee or "error" in employee:
        return None

    return employee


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
# STEP 5: CALCULATE PRIORITY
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
# STEP 6: CHECK HUMAN REVIEW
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
# STEP 7: SAVE JSON OUTPUT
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


# ==========================================
# UNKNOWN SERVICE FALLBACK
# ==========================================

def handle_unknown_service(
    ticket,
    classification,
    run_id
):
    """
    Handle tickets where the affected service
    cannot be identified.

    No service-specific actions are executed.
    """

    ticket_id = ticket["ticket_id"]

    print("\nUNKNOWN SERVICE FALLBACK")
    print("Ticket:", ticket_id)

    # Assess impact and urgency from available evidence
    assessment = assess_impact_urgency(ticket)

    priority_result = calculate_ticket_priority(
        impact=assessment["impact"],
        urgency=assessment["urgency"],
        plant_stopped=assessment["plant_stopped"],
        security_exposure=assessment["security_exposure"],
        payroll_at_risk=assessment["payroll_at_risk"]
    )

    priority = priority_result["priority"]

    missing_info = [
        "Affected application, device, or service",
        "Specific error or symptoms",
        "Number of affected users",
        "Whether business or production work is stopped"
    ]

    review_reasons = []

    review_reasons.append("unknown_service")

    if priority in ("P1", "P2"):
        review_reasons.append("p1_p2")

    if classification.confidence < 0.78:
        review_reasons.append("low_confidence")

    if assessment["confidence"] < 0.78:
        if "low_confidence" not in review_reasons:
            review_reasons.append("low_confidence")

    # An unidentified service requires clarification.
    # Keep the ticket in human review.
    mandatory_review = True

    if not review_reasons:
        review_reasons.append("low_confidence")

    resolver_group = "RG-SD-L1"

    proposed_action = {
        "action": "assign_ticket",
        "resolver_group_id": resolver_group
    }

    approval_result = submit_for_approval(
        ticket_id=ticket_id,
        proposed_action=proposed_action,
        reason=review_reasons
    )

    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="review",
        result={
            "tool": "submit_for_approval",
            "approval_id": approval_result["approval_id"],
            "status": approval_result["status"],
            "already_exists": approval_result["already_exists"],
            "review_reasons": review_reasons
        },
        confidence=classification.confidence
    )

    result = {
        "ticket_id": ticket_id,
        "approval_id": approval_result["approval_id"],
        "category": classification.category,
        "subcategory": classification.subcategory,
        "service_id": None,
        "impact": assessment["impact"],
        "urgency": assessment["urgency"],
        "priority": priority,
        "resolver_group_id": resolver_group,
        "related_incident_id": None,
        "duplicate_of": None,
        "mandatory_review": mandatory_review,
        "review_reasons": review_reasons,
        "proposed_actions": [
            "submit_for_approval"
        ],
        "confidence": classification.confidence,
        "evidence": [
            {
                "source": "ticket",
                "ref_id": ticket_id,
                "note": (
                    "Insufficient information to identify "
                    "the affected service"
                )
            },
            {
                "source": "policy",
                "ref_id": "priority_matrix",
                "note": (
                    f"Impact {assessment['impact']} x "
                    f"Urgency {assessment['urgency']} "
                    f"= {priority}"
                )
            }
        ],
        "missing_info": missing_info,
        "reply_draft": None
    }

    print("\nFallback triage completed.")
    print("Priority:", priority)
    print("Human review:", mandatory_review)
    print("Approval:", approval_result["approval_id"])

    return result

# ============================================================
# EMAIL NOTIFICATIONS
# ============================================================

def send_ticket_notifications(ticket, result):

    email_service = EmailService(dry_run=True)

        # Retrieve employee information
    employee = get_employee(
        ticket["requester_id"]
    )

    # Use employee name when available
    requester_name = (
        employee.get("name", ticket["requester_id"])
        if employee
        else ticket["requester_id"]
    )


    # Build the email template data
    email_ticket = {
        "number": ticket["ticket_id"],
        "approval_id": result.get("approval_id") or "Not available",

        "requester": requester_name,
        "requester_id": requester_name,
        "short_description": ticket.get("subject", ""),
        "priority": result["priority"],
        "category": result["category"],
        "subcategory": result["subcategory"],
        "service_id": result["service_id"],
        "assignment_group": result["resolver_group_id"],
        "missing_information": ", ".join(
            result.get("missing_info", [])
        ),
        "review_reason": ", ".join(
            result.get("review_reasons", [])
        ),
        "confidence": result.get("confidence", ""),
        "ticket_url": ticket.get("ticket_url", "")
    }

    # Notify requester
    requester_sent = email_service.notify_requester(
        email_ticket
    )

    # Check mandatory review
    if result["mandatory_review"]:

        # Notify Incident Ticket Supervisor
        reviewer_sent = (
            email_service.notify_mandatory_reviewer(
                email_ticket
            )
        )

        return {
            "dry_run": True,
            "requester_status": (
            "simulated" if requester_sent else "failed"
            ),
            "reviewer_status": (
            "simulated" if reviewer_sent else "failed"
            ),
            "assignment_status": "withheld_pending_review"
        }

    # No mandatory review required
    # Assignment notification should only be sent
    # after assignment has actually been completed.

    return {
        "dry_run": True,
        "requester_status": (
        "simulated" if requester_sent else "failed"
        ),
        "reviewer_status": "not_required",
        "assignment_status": "not_sent"
    }

# ============================================================
# STEP 8: AGENT ORCHESTRATION
# ============================================================

# ==========================================
# RESOLVER GROUP SELECTION
# ==========================================

def determine_resolver_group(
    category,
    subcategory,
    service,
    employee
):
    vip_or_board = (
        is_true(employee.get("vip_flag"))
        or is_true(employee.get("board_flag"))
    )

    if category.strip().lower() == "security":
        return "RG-SOC"

    if vip_or_board:
        return "RG-EXEC"
    
    # Device onboarding and configuration requests
    # require endpoint support rather than general how-to routing.
    if (
        category.strip().lower() == "service request"
        and subcategory.strip().lower() == "how_to"
        and service.get("service_id") == "SVC-MOBILE"
    ):
        return "RG-EUC"

    if (
        category.strip().lower() == "service request"
        and subcategory.strip().lower() == "how_to"
    ):
        return "RG-SD-L1"

    return service["default_resolver_group_id"]


def detect_deadline_conflict(ticket):
    """
    Detect conflicting explicit deadline times.

    This is intentionally conservative:
    both subject and description must mention
    a deadline and provide different times.
    """

    subject = str(ticket.get("subject") or "")
    description = str(ticket.get("description") or "")

    deadline_words = (
        "deadline",
        "due",
        "close"
    )

    subject_lower = subject.casefold()
    description_lower = description.casefold()

    if not any(word in subject_lower for word in deadline_words):
        return False

    if not any(word in description_lower for word in deadline_words):
        return False

    time_pattern = (
        r"\b(?:1[0-2]|0?[1-9])"
        r"(?::[0-5][0-9])?"
        r"\s*(?:am|pm|et|utc)\b"
    )

    subject_times = set(
        re.findall(time_pattern, subject_lower)
    )

    description_times = set(
        re.findall(time_pattern, description_lower)
    )

    if not subject_times or not description_times:
        return False

    return subject_times.isdisjoint(description_times)

# ==========================================
# EVIDENCE CONFLICT DETECTION
# ==========================================

def detect_conflicting_evidence(
        ticket,
        employee,
        service,
        subcategory,
        incident_matches=None
    ):
        ticket_site = str(
            ticket.get("site") or ""
        ).strip().casefold()

        employee_site = str(
            employee.get("site") or ""
        ).strip().casefold()

        site_mismatch = (
            bool(ticket_site)
            and bool(employee_site)
            and ticket_site != employee_site
        )

        is_system_account = (
            str(employee.get("employee_id") or "")
            == "E19999"
        )

        identity_sensitive = (
            service.get("service_id") == "SVC-IAM"
            and subcategory in {
                "mfa_issue",
                "password_reset",
                "account_lockout"
            }
        )

        identity_site_conflict = (
            site_mismatch
            and not is_system_account
            and identity_sensitive
        )

        # Weak or rejected incident candidates do not
        # establish conflicting ticket evidence.
        deadline_conflict = detect_deadline_conflict(ticket)

        return (identity_site_conflict
                or deadline_conflict)


def triage_ticket(ticket_id):

    run_id = str(uuid.uuid4())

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
    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="context",
        result={
            "tool": "get_employee_context",
            "requester_id": ticket["requester_id"],
            "status": (
                "success" if employee else "not_found"
            )
        },
        confidence=None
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

    # ==========================================
    # HANDLE UNKNOWN SERVICE
    # ==========================================

    if classification.service_id is None:

        return handle_unknown_service(
            ticket=ticket,
            classification=classification,
            run_id=run_id
        )

    category = classification.category
    subcategory = classification.subcategory
    service_id = classification.service_id
    classification_confidence = classification.confidence

    # Preserve the existing value until impact/urgency
    # assessment has completed.
    confidence = classification_confidence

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

    # ==========================================
    # INCIDENT CORRELATION
    # ==========================================

    print("\nChecking related incidents...")

    incident_matches = find_related_incidents(
        ticket=ticket,
        employee=employee,
        service_id=classification.service_id
    )

    # Display each incident candidate
    for match in incident_matches:

        print(
            f"Incident: {match['incident_id']} | "
            f"Match: {match['match_status']} | "
            f"Score: {match['confidence']}"
        )

        print("Evidence:", match["evidence"])
        print("Conflicts:", match["conflicts"])


    # Record ONE audit event for the lookup
    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="context",
        result={
            "tool": "find_related_incidents",
            "matches": incident_matches,
            "status": "completed"
        },
        confidence=None)

    # ==========================================
    # KNOWLEDGE BASE SEARCH
    # ==========================================

    print("\nSearching LRI knowledge base...")

    kb_query = (
        ticket["subject"] + " " +
        ticket["description"]
    )

    kb_results = search_knowledge_base(
        service_id=classification.service_id,
        query=kb_query,
        limit=5
    )

    print(
        f"Knowledge articles found: {len(kb_results)}"
    )

    #Display matching articles
    for article in kb_results:

        print("\nArticle:", article["kb_id"])
        print("Title:", article["title"])
        print("Status:", article["status"])

        print(
            "Safe for reply:",
            article["safe_for_agent_reply"]
        )

        print(
            "Match score:",
            article["match_score"]
        )


    # Identify approved troubleshooting articles
    safe_kb_articles = [
        article
        for article in kb_results
        if (
            article["status"] == "current"
            and article["safe_for_agent_reply"] is True
            and article["steps"]
        )
    ]

    print(
        "\nApproved troubleshooting articles:",
        len(safe_kb_articles)
    )


    # Record ONE audit event
    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="context",
        result={
            "tool": "search_knowledge_base",
            "service_id": classification.service_id,
            "articles_found": len(kb_results),
            "article_ids": [
                article["kb_id"]
                for article in kb_results
            ],
            "approved_articles": [
                article["kb_id"]
                for article in safe_kb_articles
            ],
            "status": "completed"
        },
        confidence=None
    )

    # ==========================================
    # SIMILAR HISTORICAL TICKETS
    # ==========================================

    print("\nSearching historical tickets...")

    similar_tickets = find_similar_tickets(
        ticket=ticket,
        service_id=service_id,
        limit=5
    )

    print(
        f"Similar historical tickets: "
        f"{len(similar_tickets)}"
    )

    for historical_ticket in similar_tickets:

        print(
            "Historical ticket:",
            historical_ticket.get("ticket_id"),
            "Similarity:",
            historical_ticket.get("similarity_score")
            )

    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="context",
        result={
            "tool": "find_similar_tickets",
            "matches": similar_tickets,
            "status": "completed"
        },
        confidence=None
    )

    print("\nService Information:")
    print("Service ID:", service["service_id"])
    print("Service:", service["name"])
    print("Criticality:", service["criticality"])
    print(
        "Resolver Group:",
        service["default_resolver_group_id"]
    )


    # ==========================================
    # AI IMPACT AND URGENCY ASSESSMENT
    # ==========================================

    print("\nAssessing ticket impact and urgency...")

    assessment = assess_impact_urgency(
        ticket=ticket,
        incident_matches=incident_matches,
        employee=employee,
        service=service
        )
    assessment_confidence = assessment["confidence"]
    confidence = round(
        min(
            classification_confidence,
            assessment_confidence
        ),
        2
    )

    impact = assessment["impact"]
    urgency = assessment["urgency"]

    print("\nIMPACT AND URGENCY RESULTS")
    print("Impact:", impact)
    print("Urgency:", urgency)
    print("Confidence:", assessment["confidence"])
    print("Reasoning:", assessment["reasoning"])

    print("\nPOTENTIAL PRIORITY OVERRIDES")
    print("Production stopped:", assessment["plant_stopped"])
    print("Security exposure:", assessment["security_exposure"])
    print("Payroll at risk:", assessment["payroll_at_risk"])

    # ==========================================
    # DETERMINISTIC PRIORITY CALCULATION
    # ==========================================

    priority_result = calculate_ticket_priority(
        impact=impact,
        urgency=urgency,
        plant_stopped=assessment["plant_stopped"],
        security_exposure=assessment["security_exposure"],
        payroll_at_risk=assessment["payroll_at_risk"]
        )

    priority = priority_result["priority"]

    print("\nFINAL PRIORITY")
    print("Priority:", priority)

    print(
        "Overrides applied:",
        priority_result["overrides_applied"]
    )

    print(
        "SLA:",
        priority_result["sla"]
    )


    # ==========================================
    # AUDIT PRIORITY ASSESSMENT
    # ==========================================

    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="triage",
        result={
            "action": "priority_calculation",
            "impact": impact,
            "urgency": urgency,
            "priority": priority,
            "overrides_applied": (
                priority_result["overrides_applied"]
            ),
            "assessment_reasoning": (
                assessment["reasoning"]
            ),
            "assessment_confidence": (
                assessment["confidence"]
            ),
            "status": "provisional"
        },
        confidence=assessment["confidence"]
        )

    # ==========================================
    # CONTEXT-AWARE CONFLICT DETECTION
    # ==========================================

    # Incident candidate mismatches are not automatically
    # contradictions in the ticket's evidence.

    assessment_requires_review = (assessment.get("needs_review") is True)

    conflicting_evidence = detect_conflicting_evidence(
        ticket=ticket,
        employee=employee,
        service=service,
        subcategory=subcategory,
        incident_matches=incident_matches)


    # =========================================
    # CHECK HUMAN REVIEW
    # =========================================

    review_result = check_human_review(
        priority=priority,
        category=category,
        subcategory=subcategory,
        service_id=service["service_id"],
        employee=employee,
        confidence=classification_confidence,
        conflicting_evidence=conflicting_evidence
    )

    # ==========================================
    # CHECK ASSESSMENT CONFIDENCE
    # ==========================================

    if assessment["confidence"] < 0.78:

        review_result["mandatory_review"] = True

        if "low_confidence" not in review_result["review_reasons"]:
            review_result["review_reasons"].append(
                "low_confidence"
            )

    # ==========================================
    # ASSESSMENT REQUIRES REVIEW
    # ==========================================

    if assessment_requires_review:

        review_result["mandatory_review"] = True

        if "low_confidence" not in review_result["review_reasons"]:

            review_result["review_reasons"].append(
                "low_confidence"
            )

    # ==========================================
    # DETERMINE RESOLVER GROUP
    # ==========================================

    resolver_group = determine_resolver_group(
        category=category,
        subcategory=subcategory,
        service=service,
        employee=employee
    )

    # ==========================================
    # HUMAN APPROVAL
    # ==========================================

    approval_result = None

    if review_result["mandatory_review"]:

        # Prepare proposed assignment

        proposed_action = {
            "action": "assign_ticket",
            "resolver_group_id": resolver_group
        }

        print(json.dumps({
            "ticket_id": ticket_id,
            "proposed_action": proposed_action,
            "reason": review_result["review_reasons"]
        }, indent=2))

        approval_result = submit_for_approval(
            ticket_id=ticket_id,
            proposed_action=proposed_action,
            reason=review_result["review_reasons"]
        )

        # Record approval event

        log_agent_action(
            run_id=run_id,
            ticket_id=ticket_id,
            step="review",
            result={
                "tool": "submit_for_approval",
                "approval_id": approval_result["approval_id"],
                "status": approval_result["status"],
                "already_exists": approval_result["already_exists"],
                "review_reasons": review_result["review_reasons"]
            },
            confidence=confidence
            )

        print("\nHuman approval requested!")
        print(
            "Approval ID:",
            approval_result["approval_id"]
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

    # Preserve candidate-only behavior unless Foundry validates a
    # strong symptom-level relationship against the candidate IDs.
    related_incident_id = None
    correlation = None
    if incident_matches:
        # Correlation is advisory. Never invent an ID or bypass review.
        correlation = correlate_incidents(ticket, incident_matches)
        proposed_id = correlation.get("related_incident_id")
        allowed_ids = {item["incident_id"] for item in incident_matches}
        if (proposed_id in allowed_ids
                and correlation.get("confidence", 0) >= 0.90
                and not correlation.get("needs_review", True)
                and not next((item.get("conflicts") for item in incident_matches
                              if item["incident_id"] == proposed_id), [])):
            related_incident_id = proposed_id
        log_agent_action(
            run_id=run_id, ticket_id=ticket_id, step="triage",
            result={"action": "incident_correlation",
                    "suggested_id": proposed_id,
                    "accepted_id": related_incident_id,
                    "reason": correlation.get("reason", ""),
                    "needs_review": correlation.get("needs_review", True)},
            confidence=correlation.get("confidence")
        )

    # --------------------------------------------------------
    # CURRENT-INBOX DUPLICATE VALIDATION (ADVISORY)
    # --------------------------------------------------------
    duplicate_of = None
    duplicate_candidates = find_current_duplicates(ticket=ticket, limit=5)
    if duplicate_candidates:
        duplicate_result = validate_duplicate(ticket, duplicate_candidates)
        proposed_parent = duplicate_result.get("duplicate_of")
        valid_parents = {c["parent_ticket_id"]: c for c in duplicate_candidates}
        candidate = valid_parents.get(proposed_parent)
        # Defense in depth: do not accept self-links, later/equal tickets,
        # unsupported parent IDs, or unreviewed/low-confidence guesses.
        parent_ticket = get_ticket(proposed_parent) if candidate else None
        if (candidate is not None
                and parent_ticket is not None
                and proposed_parent != ticket_id
                and parent_ticket["created_utc"] < ticket["created_utc"]
                and parent_ticket["requester_id"] == ticket["requester_id"]
                and duplicate_result.get("confidence", 0) >= 0.90
                and duplicate_result.get("needs_review") is False):
            duplicate_of = proposed_parent
        log_agent_action(
            run_id=run_id, ticket_id=ticket_id, step="triage",
            result={
                "action": "duplicate_validation",
                "candidate_ids": list(valid_parents),
                "proposed_parent": proposed_parent,
                "accepted_parent": duplicate_of,
                "reason": duplicate_result.get("reason", ""),
                "needs_review": duplicate_result.get("needs_review", True),
            },
            confidence=duplicate_result.get("confidence"),
        )

    # --------------------------------------------------------
    # Build structured JSON result
    # --------------------------------------------------------

    # ==========================================
    # BUILD ADDITIONAL EVIDENCE
    # ==========================================

    additional_evidence = []

    # Incident candidates
    for match in incident_matches:

        additional_evidence.append({
            "source": "incident",
            "ref_id": match["incident_id"],
            "note": (
                f"Candidate match: {match['match_status']}"
            )
        })


    # Knowledge articles
    for article in safe_kb_articles:

        additional_evidence.append({
            "source": "kb",
            "ref_id": article["kb_id"],
            "note": article["title"]
        })


    # Historical tickets
    for historical_ticket in similar_tickets:
        historical_id = historical_ticket.get("ticket_id")

        if not isinstance(historical_id, str) or not historical_id.strip():
            continue

        additional_evidence.append({
            "source": "ticket",
            "ref_id": historical_id,
            "note": "Similar historical ticket"
            })

    result = {
        "ticket_id": ticket["ticket_id"],
        "approval_id": (
            approval_result["approval_id"]
            if approval_result
            else None
        ),
        "category": category,
        "subcategory": subcategory,
        "service_id": service["service_id"],
        "impact": impact,
        "urgency": urgency,
        "priority": priority,
        "resolver_group_id": resolver_group,
        "related_incident_id": related_incident_id,
        "duplicate_of": duplicate_of,
        "mandatory_review": (
            review_result["mandatory_review"]
        ),
        "review_reasons": (
            review_result["review_reasons"]
        ),
        "proposed_actions": (
        ["submit_for_approval"]
        if review_result["mandatory_review"]
        else [
            "update_ticket",
            "assign_ticket",
            "draft_user_reply"
            ]
            ),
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

    result["evidence"].extend(additional_evidence)

    print(
    "\nInitial investigation completed successfully!"
    )

    return result


# ============================================================
# STEP 10: START APPLICATION
# ============================================================

def main():

    # ==========================================
    # SINGLE-TICKET RECOVERY MODE
    # ==========================================

    import sys
    import os

    if len(sys.argv) == 2:

        ticket_id = sys.argv[1].strip()

        output_path = BASE_DIR / "triage_output.json"
        failure_path = BASE_DIR / "batch_failures.json"

        if not output_path.exists():
            raise FileNotFoundError(
                "Existing triage_output.json not found"
            )

        with output_path.open(
            "r", encoding="utf-8"
        ) as file:
            existing_results = json.load(file)

        existing_ids = {
            item["ticket_id"]
            for item in existing_results
        }

        if ticket_id in existing_ids:
            raise ValueError(
                f"{ticket_id} already has a successful result"
            )

        if len(existing_results) != 59:
            raise ValueError(
                f"Expected 59 existing results, "
                f"found {len(existing_results)}"
            )

        # Confirm ticket exists in the source dataset.
        if get_ticket(ticket_id) is None:
            raise ValueError(
                f"Ticket not found: {ticket_id}"
            )

        print(f"\nRetrying failed ticket: {ticket_id}")

        # Process only the requested ticket.
        # Do not reset the approval queue.
        result = triage_ticket(ticket_id)

        if result is None:
            raise ValueError(
                f"No result returned for {ticket_id}"
            )

        if result["ticket_id"] != ticket_id:
            raise ValueError(
                "Returned ticket ID does not match request"
            )

        existing_results.append(result)

        # Preserve original inbox order.
        import csv

        with (BASE_DIR / "data" / "tickets_inbox.csv").open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            inbox_ids = [
                row["ticket_id"]
                for row in csv.DictReader(file)
            ]

        if (
            len(inbox_ids) != 60
            or len(set(inbox_ids)) != 60
            or {r["ticket_id"] for r in existing_results}
               != set(inbox_ids)
        ):
            raise ValueError(
                "Recovered output does not contain "
                "exactly the expected 60 ticket IDs"
            )

        if len(existing_results) != len({
            r["ticket_id"] for r in existing_results
        }):
            raise ValueError(
                "Duplicate ticket IDs found in recovered results"
            )

        results_by_id = {
            r["ticket_id"]: r
            for r in existing_results
        }

        ordered_results = [
            results_by_id[tid]
            for tid in inbox_ids
        ]

        # Write to a temporary file before replacing output.
        temporary_path = output_path.with_suffix(".tmp")

        with temporary_path.open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(
                ordered_results,
                file,
                indent=4,
                ensure_ascii=False
            )

        os.replace(temporary_path, output_path)

        # Remove the recovered ticket from failure records.
        if failure_path.exists():

            with failure_path.open(
                "r", encoding="utf-8"
            ) as file:
                failures = json.load(file)

            failures = [
                failure
                for failure in failures
                if failure["ticket_id"] != ticket_id
            ]

            with failure_path.open(
                "w", encoding="utf-8"
            ) as file:
                json.dump(failures, file, indent=2)

        print("\nRECOVERY COMPLETE")
        print("Successful tickets:", len(ordered_results))
        print("Recovered ticket:", ticket_id)

        return

    print("\nLRI HELPDESK BATCH TRIAGE")
    print("=========================")

    # Archive previous synthetic test approvals

    reset_test_approval_queue()

    # ==========================================
    # LOAD ALL INCOMING TICKETS
    # ==========================================

    import csv

    ticket_file = BASE_DIR / "data" / "tickets_inbox.csv"
    with ticket_file.open(
        "r",
        encoding="utf-8-sig",
        newline=""
        ) as file:

        reader = csv.DictReader(file)

        ticket_ids = [
            row["ticket_id"]
            for row in reader
            if row.get("ticket_id")
        ]

    print(
        f"\nTickets loaded for processing: "
        f"{len(ticket_ids)}"
    )

    if len(ticket_ids) != len(set(ticket_ids)):
        raise ValueError(
            "Duplicate ticket IDs found in the inbox."
        )

    if len(ticket_ids) != 60:
        raise ValueError(
            f"Expected 60 tickets, found {len(ticket_ids)}."
        )

    results = []
    failures = []

        # ==========================================
    # PROCESS INCOMING TICKETS
    # ==========================================

    for ticket_id in ticket_ids:

        print(f"\nProcessing {ticket_id}...")

        try:

            # Step 1: Run ticket triage
            result = triage_ticket(ticket_id)

            if result is None:
                raise ValueError(
                    "No triage result returned"
                )

            # Step 2: Record successful triage
            results.append(result)

            # Step 3: Retrieve original ticket
            ticket = get_ticket(ticket_id)

            # Step 4: Send email notifications
            try:

                notification_result = send_ticket_notifications(
                    ticket,
                    result
                )

                result["email_notifications"] = (
                    notification_result
                )

                print(
                    "Email notifications:",
                    notification_result
                )

            except Exception as email_error:

                print(
                    f"WARNING: Email notification failed "
                    f"for {ticket_id}: {email_error}"
                )

                result["email_notifications"] = {
                    "status": "failed",
                    "error": str(email_error)
                }

            # Step 5: Report successful processing
            print(f"SUCCESS: {ticket_id}")

        except Exception as error:

            # Record failed ticket
            failures.append({
                "ticket_id": ticket_id,
                "error": str(error)
            })

            print(f"FAILED: {ticket_id}: {error}")

            # Audit only failed tickets
            try:

                log_agent_action(
                    run_id=str(uuid.uuid4()),
                    ticket_id=ticket_id,
                    step="review",
                    result={
                        "action": "batch_processing",
                        "status": "failed",
                        "error_type": type(error).__name__,
                        "error_message": str(error)
                    },
                    confidence=None
                )

            except Exception as audit_error:

                print(
                    "WARNING: Failure audit could not be written:",
                    audit_error
                )

    # Save all successful results
    save_triage_output(results)

    failure_file = BASE_DIR / "batch_failures.json"

    with failure_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            failures,
            file,
            indent=2
        )

    print("\nBATCH SUMMARY")
    print("Successful:", len(results))
    print("Failed:", len(failures))

    expected_count = len(ticket_ids)

    if len(results) != expected_count:

        print("\nWARNING: Batch incomplete!")

        print(
            f"Expected {expected_count} tickets, "
            f"processed {len(results)} successfully."
        )

    else:

        print(
            "\nSUCCESS: All requested tickets processed!"
        )


if __name__ == "__main__":
    main()
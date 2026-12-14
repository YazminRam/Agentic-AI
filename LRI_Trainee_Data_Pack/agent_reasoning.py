# ==========================================
# LRI AGENT REASONING
# AI Ticket Classification
# ==========================================

import csv
import json
from pathlib import Path
from dataclasses import dataclass

from azure.identity import AzureCliCredential

from foundry_client import (
    MODEL_DEPLOYMENT,
    create_project_client,
    get_model_client
)


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

SERVICES_FILE = BASE_DIR / "data" / "services.csv"

# ==========================================
# APPROVED CLASSIFICATION VALUES
# ==========================================

VALID_CATEGORIES = {
    "Access",
    "Hardware",
    "Network",
    "Application",
    "Security",
    "Service Request"
}

VALID_SUBCATEGORIES = {
    "account_locked",
    "collaboration",
    "connectivity",
    "crm",
    "data_exposure",
    "email",
    "erp",
    "field_app",
    "how_to",
    "hr_portal",
    "laptop",
    "lost_device",
    "malware",
    "mes",
    "mfa_issue",
    "mobile",
    "new_hire_setup",
    "password_reset",
    "payroll",
    "peripheral",
    "permission_request",
    "phishing",
    "printer",
    "privileged_access",
    "software_install",
    "vpn",
    "wifi"
}

# ==========================================
# CLASSIFICATION STRUCTURE
# ==========================================

@dataclass
class TicketClassification:

    category: str
    subcategory: str
    service_id: str | None
    confidence: float


# ==========================================
# LOAD SERVICES
# ==========================================

def load_services():

    with open(
        SERVICES_FILE,
        newline="",
        encoding="utf-8"
    ) as file:

        return list(csv.DictReader(file))


# ==========================================
# VALIDATE CLASSIFICATION
# ==========================================

def validate_classification(result):

    if not isinstance(result, dict):
        raise ValueError(
            "Classification must be a dictionary"
        )

    required_fields = [
        "category",
        "subcategory",
        "service_id",
        "confidence"
    ]

    for field in required_fields:

        if field not in result:
            raise ValueError(
                f"Missing classification field: {field}"
            )

    for field in ("category", "subcategory"):

        if (
            not isinstance(result[field], str)
            or not result[field].strip()
        ):
            raise ValueError(
                f"{field} must be a nonempty string"
            )

    # Validate approved categories
    if result["category"] not in VALID_CATEGORIES:
        raise ValueError(
            f"Invalid category: {result['category']}"
        )

    # Validate approved subcategories
    if result["subcategory"] not in VALID_SUBCATEGORIES:
        raise ValueError(
            f"Invalid subcategory: {result['subcategory']}"
        )

    service_id = result["service_id"]

    if service_id is not None:

        if (
            not isinstance(service_id, str)
            or not service_id.strip()
        ):
            raise ValueError(
                "service_id must be a nonempty string or null"
            )

    confidence = result["confidence"]

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):

        raise ValueError(
            "Confidence must be between 0 and 1"
        )

    valid_services = {
        service["service_id"]
        for service in load_services()
    }

    if (
        service_id is not None
        and service_id not in valid_services
    ):
        raise ValueError(
            "AI returned an unknown service ID"
        )

    return TicketClassification(
        category=result["category"],
        subcategory=result["subcategory"],
        service_id=result["service_id"],
        confidence=float(confidence)
    )


# ==========================================
# AI TICKET CLASSIFICATION
# ==========================================

def classify_ticket(ticket):

    if not MODEL_DEPLOYMENT:
        raise ValueError(
            "FOUNDRY_MODEL_DEPLOYMENT is not configured"
        )

    services = load_services()

    service_catalog = "\n".join(
        f"{service['service_id']}: "
        f"{service['name']} - "
        f"{service['description']}"
        for service in services
    )

    category_options = "\n".join(
        sorted(VALID_CATEGORIES)
        )

    subcategory_options = "\n".join(
        sorted(VALID_SUBCATEGORIES)
        )

    prompt = f"""
    You are an IT Helpdesk Triage Agent for
    Lydian Ridge Industries (LRI).

    Analyze the following helpdesk ticket.

    TICKET SUBJECT:
    {ticket['subject']}

    TICKET DESCRIPTION:
    {ticket['description']}

    AVAILABLE SERVICES:
    {service_catalog}

    APPROVED CATEGORIES:
    {category_options}

    APPROVED SUBCATEGORIES:
    {subcategory_options}

    CLASSIFICATION RULES:

    - Select exactly one approved category.
    - Select exactly one approved subcategory.
    - Use the exact spelling and capitalization.
    - Do not invent category or subcategory values.
    - Do not create descriptive alternatives.
    - If the service cannot be identified reliably, return service_id as null.
    - Lower confidence when the ticket is ambiguous.

    TASK:

    1. Identify the ticket category.
    2. Identify the subcategory.
    3. Identify the primary affected service.
    4. Provide a classification confidence score.

    CATEGORY VALIDATION RULES:

    - You must select category from the approved category list provided below.
    - Do not invent category names.
    - Do not create synonyms.
    - Return the exact spelling and capitalization.
    - If the ticket is ambiguous, use the approved fallback category.

    RULES:

    - Only select service IDs from the catalog.
    - Base decisions on ticket information.
    - Never invent services.
    - Distinguish the affected service from applications mentioned as consequences.
    - Lower confidence when information is unclear.
    - Confidence must be between 0 and 1.
    - Return only valid JSON.
    - Do not include Markdown formatting.
    
    CLASSIFICATION DECISION GUIDANCE:

    1. DISTINGUISH APPLICATION FROM HARDWARE

    When a ticket involves a named application,
    collaboration platform, or integrated room system,
    identify the actual failing component.

    Do not classify an issue as Hardware solely
    because a display, screen, or device is mentioned.

    If the failure occurs within a collaboration
    application or room-system integration, consider
    Application unless physical hardware failure
    is supported by evidence.

    2. DISTINGUISH ACCESS REQUESTS FROM APPLICATION FAILURES

    Access:
    The employee explicitly requests new permissions,
    a new role, or additional access.

    Application:
    The employee reports that an existing business
    workflow fails because of an application error,
    including authorization or role-assignment errors.

    Do not assume that every "access denied" or
    "role not assigned" message is a new access request.

    If the evidence does not establish whether
    access was previously authorized, acknowledge
    that uncertainty.

    Never recommend granting permissions without
    the required authorization.

    3. DISTINGUISH SERVICE REQUESTS FROM INCIDENTS

    Service Request:
    The employee requests information, instructions,
    setup assistance, or a routine service.

    Application or Hardware Incident:
    An existing application, device, or service
    is malfunctioning.

    A question about how to use an application
    is not automatically an application incident.

    4. HANDLE INSUFFICIENT INFORMATION

    If the ticket lacks enough information
    to identify the affected service:

    - Do not invent details.
    - Return service_id as null when appropriate.
    - Lower classification confidence.
    - Identify missing information.
    - Allow the established clarification or
    human-review workflow to handle uncertainty.

    5. VERIFY THE FINAL CLASSIFICATION

    Before returning JSON:

    - Does the category describe the actual problem?
    - Does the subcategory match the category?
    - Is the selected service supported by evidence?
    - Am I confusing a symptom with the root cause?
    - Is the classification supported by the ticket?

    SERVICE SELECTION RULES:

    - Examine all available services carefully.
    - Select a service only when supported by the ticket description.
    - Distinguish the primary affected service from secondary applications.
    - Do not invent service IDs.
    - If the ticket is ambiguous, lower confidence.
    - If no service can be determined reliably, return service_id as null.
    
    ADDITIONAL CLASSIFICATION CALIBRATION:

    1. ENDPOINT MALFUNCTION VS HOW-TO REQUEST

    When an employee reports that an existing device,
    desktop environment, or endpoint configuration
    changed unexpectedly or stopped functioning,
    consider Hardware or the appropriate endpoint
    incident category.

    Examples include:
    - Desktop icons rearranged after an update.
    - Wallpaper or display settings unexpectedly reset.
    - Laptop peripherals malfunctioning.
    - Existing device settings no longer working.

    Do not classify an endpoint malfunction as
    Service Request/how_to merely because the
    employee asks IT to fix the problem.

    A Service Request/how_to classification is
    appropriate when the employee is requesting
    instructions rather than reporting a malfunction.

    Do not increase urgency merely because the
    employee uses words such as URGENT or ASAP.

    2. MFA FAILURE VS MFA SETUP REQUEST

    When an employee cannot authenticate, approve
    MFA prompts, or access an existing account,
    consider Access/mfa_issue.

    When the employee only requests instructions
    for setting up an authenticator and no
    authentication failure is reported, consider
    Service Request if supported by the schema.

    If the employee has a new phone but cannot
    approve sign-in requests, treat the authentication
    failure as the primary issue.

    Do not recommend bypassing MFA, resetting
    identity, or changing authentication factors
    without required verification and authorization.

    3. FINAL CLASSIFICATION CHECK

    Before returning JSON, ask:

    - Is the employee reporting a malfunction
    or asking how to perform a task?
    - Is an existing authentication workflow failing?
    - Does the selected category describe the
    actual problem rather than the user's wording?
    - Is the subcategory valid under the output schema?
    - Is the service ID supported by available evidence?

    REQUIRED OUTPUT:

    {{
        "category": "Network",
        "subcategory": "vpn",
        "service_id": "SVC-VPN",
        "confidence": 0.91
    }}

    The example demonstrates the JSON structure.
    Determine actual values independently.
    """

    # ======================================
    # CONNECT TO FOUNDRY
    # ======================================

    with (
        AzureCliCredential() as credential,
        create_project_client(credential) as project
    ):

        with get_model_client(project) as client:

            response = client.responses.create(
                model=MODEL_DEPLOYMENT,
                input=prompt
            )

    # ======================================
    # PARSE RESPONSE
    # ======================================

    classification_data = json.loads(
        response.output_text
    )

    # ======================================
    # VALIDATE RESPONSE
    # ======================================

    return validate_classification(
        classification_data
    )

# Incident correlation adapted from Ian's implementation.
def correlate_incidents(ticket, incidents):
    """
    Compare ticket symptoms with active incident candidates.

    Returns an incident ID only when the evidence supports
    a strong match. Otherwise, flags uncertainty.
    """

    if not incidents:
        return {
            "related_incident_id": None,
            "confidence": 1.0,
            "reason": "No matching active incident candidates.",
            "needs_review": False
        }

    incident_context = [
        {
            "incident_id": incident["incident_id"],
            "title": incident.get("title", ""),
            "description": incident.get("description", ""),
            "status": incident.get("status", "unknown"),
            "priority": incident.get("priority", "unknown"),
            "region": incident.get("region"),
            "started_utc": incident.get("started_utc"),
            "affected_sites": incident.get("affected_sites", []),
            "match_status": incident.get("match_status"),
            "evidence": incident.get("evidence", []),
            "conflicts": incident.get("conflicts", [])
        }
        for incident in incidents
    ]

    prompt = f"""
    You are an IT incident correlation analyst for LRI.

    Determine whether the ticket symptoms match an
    existing incident candidate.

    Ticket:
    {json.dumps({
        "subject": ticket["subject"],
        "description": ticket["description"]
    }, indent=2)}

    Incident Candidates:
    {json.dumps(incident_context, indent=2)}

    Rules:
    - Compare the actual symptoms.
    - Service and location matches alone are insufficient.
    - Do not invent incident relationships.
    - Select only an incident ID from the candidates.
    - If evidence is insufficient, return null.
    - A candidate's priority does not determine ticket priority.
    - Return only valid JSON.
    
    INCIDENT CORRELATION EVIDENCE RULES:

    1. Evaluate the incident's full description,
    not only its title.

    2. The incident description may identify
    affected workflows omitted from the title.

    3. Compare the ticket's actual symptoms with
    the incident's documented symptoms.

    4. Consider whether the ticket describes a
    plausible manifestation of the incident's
    documented degradation.

    5. Verify service compatibility, geographic
    coverage, incident status, and timing.

    6. A GLOBAL incident may affect tickets from
    multiple regions.

    7. Do not reject an otherwise supported match
    solely because the incident title is narrower
    than its description.

    8. Do not assume that all issues involving the
    same application are related.

    9. When the evidence is insufficient or
    contradictory, return no incident link
    and indicate that review is needed.

    10. Only propose an incident ID that appears
        in the provided candidate list.

    Required JSON structure:
    {{
        "related_incident_id": null,
        "confidence": 0.0,
        "reason": "Explain the evidence supporting the decision.",
        "needs_review": true
    }}
    """

    if not MODEL_DEPLOYMENT:
        raise ValueError("FOUNDRY_MODEL_DEPLOYMENT is not configured")
    with (AzureCliCredential() as credential,
          create_project_client(credential) as project):
        with get_model_client(project) as client:
            response = client.responses.create(
                model=MODEL_DEPLOYMENT,
                input=prompt
            )

    result = json.loads(response.output_text)

    if not isinstance(result, dict):
        raise ValueError("Invalid incident correlation response")

    valid_ids = {
        incident["incident_id"]
        for incident in incidents
    }

    incident_id = result.get("related_incident_id")

    if incident_id is not None and incident_id not in valid_ids:
        raise ValueError("AI returned an unknown incident ID")

    confidence = result.get("confidence")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        raise ValueError("Invalid incident correlation confidence")

    if not isinstance(result.get("reason"), str):
        raise ValueError("Missing incident correlation reason")

    if type(result.get("needs_review")) is not bool:
        raise ValueError("Invalid needs_review value")

    # Do not automatically accept uncertain correlations.
    if incident_id is not None and confidence < 0.90:
        result["related_incident_id"] = None
        result["needs_review"] = True

    return result


def validate_duplicate(ticket, candidates):
    """
    Use Microsoft Foundry to determine whether a ticket
    is a follow-up or duplicate of an earlier ticket.

    Returns a parent ticket ID only when the evidence
    strongly supports the relationship.
    """

    if not candidates:
        return {
            "duplicate_of": None,
            "confidence": 1.0,
            "reason": "No duplicate candidates found.",
            "needs_review": False
        }

    prompt = f"""
    You are an IT helpdesk duplicate ticket analyst for LRI.

    Determine whether the current ticket is a duplicate
    or follow-up of an earlier ticket.

    Current Ticket:
    {json.dumps(ticket, indent=2)}

    Candidate Tickets:
    {json.dumps(candidates, indent=2)}

    Rules:
    - Compare the underlying issue, not just shared words.
    - Same requester alone does not prove duplication.
    - Follow-up messages about the same issue are duplicates.
    - Different devices, locations, or symptoms may indicate
    unrelated incidents.
    - Automated monitoring alerts must not be grouped solely
    because they share a monitoring requester.
    - Select only a parent_ticket_id from the candidates.
    - If evidence is insufficient, return null.
    - Return only valid JSON.

    Required JSON:
    {{
        "duplicate_of": null,
        "confidence": 0.0,
        "reason": "Explain the evidence.",
        "needs_review": true
    }}
    """

    if not MODEL_DEPLOYMENT:
        raise ValueError(
            "FOUNDRY_MODEL_DEPLOYMENT is not configured"
        )

    with (
        AzureCliCredential() as credential,
        create_project_client(credential) as project
    ):
        with get_model_client(project) as client:
            response = client.responses.create(
                model=MODEL_DEPLOYMENT,
                input=prompt
            )

    result = json.loads(response.output_text)

    if not isinstance(result, dict):
        raise ValueError("Invalid duplicate validation response")

    valid_ids = {
        candidate["parent_ticket_id"]
        for candidate in candidates
    }

    duplicate_id = result.get("duplicate_of")

    if duplicate_id is not None and duplicate_id not in valid_ids:
        raise ValueError("AI returned an unknown parent ticket ID")

    confidence = result.get("confidence")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        raise ValueError("Invalid duplicate confidence")

    if not isinstance(result.get("reason"), str):
        raise ValueError("Missing duplicate reasoning")

    if type(result.get("needs_review")) is not bool:
        raise ValueError("Invalid duplicate needs_review value")

    if (
        duplicate_id is not None
        and (
            confidence < 0.90
            or result["needs_review"]
        )
    ):
        result["duplicate_of"] = None
        result["needs_review"] = True

    return result
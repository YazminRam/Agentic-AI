# ============================================================
# LRI AGENT REASONING
# AI Agent Architect: Ian Giles
#
# Purpose:
# Classify IT helpdesk tickets using Microsoft Foundry GPT-4.1.
# ============================================================

import os
import csv
import json

from pathlib import Path
from dataclasses import dataclass
from openai import OpenAI


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

SERVICES_FILE = BASE_DIR / "data" / "services.csv"

MODEL_NAME = "gpt-6.1-sol"


# ============================================================
# CLASSIFICATION STRUCTURE
# ============================================================

@dataclass
class TicketClassification:
    category: str
    subcategory: str
    service_id: str
    confidence: float


# ============================================================
# LOAD AVAILABLE SERVICES
# ============================================================

def load_services():

    with open(
        SERVICES_FILE,
        newline="",
        encoding="utf-8"
    ) as file:

        return list(csv.DictReader(file))


# ============================================================
# VALIDATE AI CLASSIFICATION
# ============================================================

def validate_classification(result):

    if not isinstance(result, dict):
        raise ValueError("Classification must be a dictionary")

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

    for field in ("category", "subcategory", "service_id"):

        if (
            not isinstance(result[field], str)
            or not result[field].strip()
        ):
            raise ValueError(
                f"{field} must be a nonempty string"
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
    valid_categories = {
        "Access",
        "Hardware",
        "Network",
        "Application",
        "Security",
        "Service Request"
    }

    valid_subcategories = {
        "account_locked", "collaboration", "connectivity",
        "crm", "data_exposure", "email", "erp",
        "field_app", "how_to", "hr_portal", "laptop",
        "lost_device", "malware", "mes", "mfa_issue",
        "mobile", "new_hire_setup", "password_reset",
        "payroll", "peripheral", "permission_request",
        "phishing", "printer", "privileged_access",
        "software_install", "vpn", "wifi"
    }

    if result["category"] not in valid_categories:
        raise ValueError(
            f"Unknown category: {result['category']}"
        )

    if result["subcategory"] not in valid_subcategories:
        raise ValueError(
            f"Unknown subcategory: {result['subcategory']}"
        )

    valid_services = {
        service["service_id"]
        for service in load_services()
    }

    if result["service_id"] not in valid_services:
        raise ValueError(
            "AI returned an unknown service ID"
        )

    return TicketClassification(
        category=result["category"],
        subcategory=result["subcategory"],
        service_id=result["service_id"],
        confidence=float(confidence)
    )


# ============================================================
# AI TICKET CLASSIFICATION
# ============================================================

def classify_ticket(ticket):

    services = load_services()

    service_catalog = "\n".join(
        f"{service['service_id']}: "
        f"{service['name']} - "
        f"{service['description']}"
        for service in services
    )

    prompt = f"""
You are an IT Helpdesk Triage Agent for LRI.

Analyze the following helpdesk ticket.

Ticket Subject:
{ticket['subject']}

Ticket Description:
{ticket['description']}

Available LRI Services:
{service_catalog}

Your task:

1. Identify the ticket category.
2. Identify the ticket subcategory.
3. Identify the primary affected service.
4. Provide a classification confidence score.
Allowed Categories:
- Access
- Hardware
- Network
- Application
- Security
- Service Request

Allowed Subcategories:
- account_locked
- collaboration
- connectivity
- crm
- data_exposure
- email
- erp
- field_app
- how_to
- hr_portal
- laptop
- lost_device
- malware
- mes
- mfa_issue
- mobile
- new_hire_setup
- password_reset
- payroll
- peripheral
- permission_request
- phishing
- printer
- privileged_access
- software_install
- vpn
- wifi

Classification Rules:
- Select exactly one category from Allowed Categories.
- Select exactly one subcategory from Allowed Subcategories.
- Never invent category or subcategory values.
- Select the primary affected service from the LRI catalog.
- For setup and information requests, consider Service Request.
- Return valid JSON only.
Rules:

- Only select service IDs from the provided catalog.
- Base decisions on the ticket information.
- Do not invent services.
- Distinguish the directly affected service from
  business applications mentioned as consequences.
- If the information is unclear, lower confidence.
- Confidence must be between 0 and 1.
- Return only a valid JSON object.
- Do not include Markdown formatting.

Required JSON structure:

{{
    "category": "Network",
    "subcategory": "vpn",
    "service_id": "SVC-VPN",
    "confidence": 0.91
}}

The values above illustrate the required JSON structure.
Determine the actual values independently.
"""

    client = OpenAI(
        base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"]
    )

    response = client.responses.create(
        model=MODEL_NAME,
        input=prompt
    )

    classification_data = json.loads(
        response.output_text
    )

    return validate_classification(
        classification_data
    )
# ============================================================
# AI IMPACT AND URGENCY ASSESSMENT
# ============================================================

def assess_impact_urgency(ticket, employee, service, incidents):
    """
    Ask Microsoft Foundry to assess impact and urgency
    using the official LRI priority policy.

    Python will calculate the final priority separately.
    """

    policy_file = BASE_DIR / "reference" / "priority_matrix.json"

    with open(policy_file, encoding="utf-8") as file:
        policy = json.load(file)

    assessment_context = {
        "ticket": {
            "subject": ticket["subject"],
            "description": ticket["description"]
        },
        "employee": {
            "department": employee["department"],
            "site": employee["site"],
            "region": employee["region"]
        },
        "service": {
            "name": service["name"],
            "criticality": service["criticality"]
        },
        "incident_candidates": [
            {
                "incident_id": incident["incident_id"],
                "title": incident["title"],
                "status": incident["status"]
            }
            for incident in incidents
        ],
        "impact_rules": policy["impact"],
        "urgency_rules": policy["urgency"]
    }

    prompt = f"""
You are an IT helpdesk impact and urgency assessor.

Evaluate the following ticket using the official
LRI impact and urgency definitions.

Context:
{json.dumps(assessment_context, indent=2)}

Rules:
- Impact and urgency must each be integers 1, 2, or 3.
- Use only evidence in the provided context.
- Do not invent deadlines, affected users, or workarounds.
- A critical service alone does not prove impact 1.
- An incident candidate is not a confirmed relationship.
- If the deadline is unknown, do not assume it is under 4 hours.
- If the evidence is incomplete, identify missing information.
- Explain each assessment briefly.
- Return only valid JSON, without Markdown.

Required JSON fields:
impact, urgency, impact_reason, urgency_reason,
missing_info, needs_review

Use this JSON structure:
{{
    "impact": 2,
    "urgency": 2,
    "impact_reason": "Explanation based on evidence",
    "urgency_reason": "Explanation based on evidence",
    "missing_info": [],
    "needs_review": false
}}

The numbers shown are examples, not predetermined answers.
"""

    client = OpenAI(
        base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"]
    )

    response = client.responses.create(
        model=MODEL_NAME,
        input=prompt
    )

    assessment = json.loads(response.output_text)

    if not isinstance(assessment, dict):
        raise ValueError("Invalid impact/urgency assessment")

    for field in ("impact", "urgency"):
        value = assessment.get(field)

        if type(value) is not int or value not in (1, 2, 3):
            raise ValueError(f"Invalid {field}: {value}")

    for field in ("impact_reason", "urgency_reason"):
        if not isinstance(assessment.get(field), str):
            raise ValueError(f"Invalid {field}")

    if not isinstance(assessment.get("missing_info"), list):
        raise ValueError("missing_info must be a list")

    if not all(
        isinstance(item, str)
        for item in assessment["missing_info"]
    ):
        raise ValueError("missing_info entries must be strings")

    if type(assessment.get("needs_review")) is not bool:
        raise ValueError("needs_review must be a boolean")

    return assessment
# ============================================================
# AI INCIDENT CORRELATION
# ============================================================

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
            "title": incident["title"],
            "status": incident["status"],
            "priority": incident["priority"]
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

Required JSON structure:
{{
    "related_incident_id": null,
    "confidence": 0.0,
    "reason": "Explain the evidence supporting the decision.",
    "needs_review": true
}}
"""

    client = OpenAI(
        base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"]
    )

    response = client.responses.create(
        model=MODEL_NAME,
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
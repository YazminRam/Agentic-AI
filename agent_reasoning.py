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

    SERVICE SELECTION RULES:

    - Examine all available services carefully.
    - Select a service only when supported by the ticket description.
    - Distinguish the primary affected service from secondary applications.
    - Do not invent service IDs.
    - If the ticket is ambiguous, lower confidence.
    - If no service can be determined reliably, return service_id as null.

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
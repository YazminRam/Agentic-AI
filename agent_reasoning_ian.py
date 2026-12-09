# ============================================================
# LRI AGENT REASONING
# AI Agent Architect: Ian Giles
#
# Purpose:
# Classify IT helpdesk tickets using Microsoft Foundry GPT-6.1.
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
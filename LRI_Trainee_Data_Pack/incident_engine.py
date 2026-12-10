import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INCIDENT_FILE = (
    BASE_DIR / "data" / "active_incidents.json"
)


def load_incidents():
    with INCIDENT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:
        data = json.load(file)

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        incidents = data.get("incidents", [])
        if isinstance(incidents, list):
            return incidents

    raise ValueError("Unexpected incident data structure")


def normalize(value):
    return str(value or "").strip().lower()

def normalize_site(value):
    """
    Normalize common location naming differences.
    """

    site = normalize(value)

    replacements = {
        " office": "",
        " campus": "",
        " location": ""
    }

    for old, new in replacements.items():
        site = site.replace(old, "")

    return site.strip()


def symptom_tokens(text):
    """
    Normalize common helpdesk symptom wording.
    """

    text = normalize(text)

    replacements = {
        "disconnecting": "drop",
        "disconnections": "drop",
        "disconnects": "drop",
        "dropping": "drop",
        "drops": "drop",
        "degraded": "unstable",
        "intermittent": "unstable"
    }

    for old, new in replacements.items():
        text = re.sub(
            rf"\b{old}\b",
            new,
            text
        )

    stopwords = {
        "the", "and", "for", "with",
        "from", "this", "that", "every",
        "since", "have", "been", "cannot",
        "cant", "into", "when", "while","few",
        "minutes", "morning", "today", "yesterday", 
        "connected", "connection"
        }

    return {
        token
        for token in re.findall(r"[a-z0-9]+", text)
        if len(token) > 2 and token not in stopwords
    }


def match_incident(ticket, employee, service_id, incident):
    """
    Compare one ticket against one incident.
    """

    evidence = []
    conflicts = []

    incident_service = incident.get("service_id")

    if normalize(incident_service) != normalize(service_id):
        return None

    evidence.append("Matching service")

    ticket_region = normalize(employee.get("region"))
    incident_region = normalize(incident.get("region"))

    if ticket_region and incident_region:
        if ticket_region == incident_region:
            evidence.append("Matching region")
        else:
            conflicts.append("Region mismatch")

    ticket_site = normalize_site(employee.get("site"))
    incident_site = normalize_site(incident.get("site"))

    if ticket_site and incident_site:
        if ticket_site == incident_site:
            evidence.append("Matching site")
        else:
            conflicts.append("Site mismatch")

    ticket_text = (
        str(ticket.get("subject", "")) + " " +
        str(ticket.get("description", ""))
    )

    incident_text = (
        str(incident.get("title", "")) + " " +
        str(incident.get("description", ""))
    )

    ticket_tokens = symptom_tokens(ticket_text)
    incident_tokens = symptom_tokens(incident_text)

    shared_tokens = ticket_tokens & incident_tokens

    if shared_tokens:
        evidence.append(
            "Shared symptom terms: " +
            ", ".join(sorted(shared_tokens))
        )

    status = normalize(incident.get("status"))

    active_statuses = {
        "open",
        "investigating",
        "identified",
        "monitoring"
    }

    if status not in active_statuses:
        return None

    evidence.append("Incident is active")

    # Conservative preliminary confidence score
    score = 0.35

    if "Matching region" in evidence:
        score += 0.15

    if "Matching site" in evidence:
        score += 0.15

    if shared_tokens:
        score += 0.25

    if conflicts:
        score -= 0.20 * len(conflicts)

    score = max(0.0, min(score, 1.0))

    if score >= 0.75 and not conflicts:
        match_status = "strong_candidate"
    elif score >= 0.50:
        match_status = "possible_candidate"
    else:
        match_status = "weak_candidate"

    return {
        "incident_id": incident.get("incident_id"),
        "match_status": match_status,
        "confidence": round(score, 2),
        "evidence": evidence,
        "conflicts": conflicts,
        "requires_verification": True
    }


def find_related_incidents(ticket, employee, service_id):

    matches = []

    for incident in load_incidents():

        result = match_incident(
            ticket,
            employee,
            service_id,
            incident
        )

        if result:
            matches.append(result)

    return sorted(
        matches,
        key=lambda item: item["confidence"],
        reverse=True
    )
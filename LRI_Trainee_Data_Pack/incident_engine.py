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

def get_affected_location(ticket, employee):
    """
    Determine the location affected by a ticket.

    Structured monitoring alerts may describe a location
    different from the monitoring account's home location.
    """

    description = str(ticket.get("description") or "")
    subject = str(ticket.get("subject") or "")

    text = subject + " " + description

    affected_region = None
    affected_site = None

    # Only interpret structured region/site fields
    # when the ticket identifies a monitoring source.
    is_monitoring_alert = bool(
        re.search(
            r"\bsource=(?:netmon|lineview-mon)\b",
            text,
            flags=re.IGNORECASE
        )
    )

    if is_monitoring_alert:

        region_match = re.search(
            r"\bregion=(NA|EMEA|APAC|LATAM)\b",
            text,
            flags=re.IGNORECASE
        )

        site_match = re.search(
            r"\bsite=([A-Za-z0-9-]+)",
            text,
            flags=re.IGNORECASE
        )

        if region_match:
            affected_region = region_match.group(1)

        if site_match:
            affected_site = site_match.group(1)

    # Ordinary tickets may explicitly identify
    # the location where the issue occurs.
    if not affected_site:
        affected_site = ticket.get("site")

    # Only use the employee region when no explicit
    # affected region was provided.
    if not affected_region:
        affected_region = employee.get("region")

    if not affected_site:
        affected_site = employee.get("site")

    return {
        "region": affected_region,
        "site": affected_site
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

    affected_location = get_affected_location(
        ticket, employee)

    ticket_region = normalize(affected_location["region"])

    incident_region = normalize(incident.get("region"))

    if ticket_region and incident_region:

        if incident_region == "global":
            evidence.append("Global incident covers ticket region")

        elif ticket_region == incident_region:
            evidence.append("Matching region")

        else:
            conflicts.append("Region mismatch")

    ticket_site = normalize_site(affected_location["site"])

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

    if ("Matching region" in evidence
        or "Global incident covers ticket region" in evidence):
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

        # Original incident evidence
        "service_id": incident.get("service_id"),
        "title": incident.get("title"),
        "description": incident.get("description"),
        "status": incident.get("status"),
        "priority": incident.get("priority"),
        "region": incident.get("region"),
        "started_utc": incident.get("started_utc"),
        "affected_sites": incident.get("affected_sites", []),
        "workaround_kb_id": incident.get("workaround_kb_id"),

        # Deterministic matching assessment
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
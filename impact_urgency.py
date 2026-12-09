import json

from azure.identity import AzureCliCredential

from foundry_client import (
    MODEL_DEPLOYMENT,
    create_project_client,
    get_model_client
)


def assess_impact_urgency(ticket, incident_matches=None):

    incident_matches = incident_matches or []

    incident_context = json.dumps(
        incident_matches,
        indent=2
    )

    if not MODEL_DEPLOYMENT:
        raise ValueError(
            "FOUNDRY_MODEL_DEPLOYMENT is not configured"
        )

    prompt = f"""You are assessing the business impact and urgency
    of an IT helpdesk ticket for Lydian Ridge Industries.

    TICKET SUBJECT:
    {ticket['subject']}

    TICKET DESCRIPTION:
    {ticket['description']}

    RELATED INCIDENT CANDIDATES:
    {incident_context}

    INCIDENT EVIDENCE RULES:

    - Incident matches are candidates, not confirmed links.
    - Consider matching service, region, site, and symptoms.
    - Do not assume the incident's priority determines
    - the ticket's priority.
    - Do not treat the heuristic match score as a probability.
    - If evidence is incomplete, acknowledge uncertainty.
    - Do not invent affected-user counts or deadlines.

    IMPACT RULES:

    1 = High:
    A site, plant, or department is affected;
    more than 50 users are affected;
    or a production or financial-critical process
    is affected.

    2 = Medium:
    A team or multiple users are affected;
    one user is blocked on a critical service;
    or the ticket is linked to an active
    multi-user incident.

    3 = Low:
    A single user is affected;
    a workaround exists;
    or the ticket is a question or request.

    URGENCY RULES:

    1 = High:
    Work is stopped or a business deadline
    is less than 4 hours away.

    2 = Medium:
    Work is degraded or a deadline is later
    today or within 2 business days.

    3  = Low:
    There is no immediate business impact.

    EVIDENCE REQUIREMENTS:

    - Intermittent disruption does not automatically
    mean work has completely stopped.

    - High urgency requires evidence that work is
    stopped or a business deadline is less than
    four hours away.

    - Month-end activity alone does not establish
    a deadline within four hours.

    - If work is degraded but not completely stopped,
    consider urgency level 2.

    - If evidence is insufficient, explain what
    additional information is needed.

    - Do not automatically adopt an incident's
     existing priority.

    OVERRIDE CONDITIONS:

    plant_stopped:
    True only when a production line is stopped.

    security_exposure:
    True when confirmed security exposure,
    malware, or a lost device is reported.

    payroll_at_risk:
    True when a payroll run is at risk.

    IMPORTANT:

    - Base decisions on evidence.
    - Do not treat "URGENT" as proof of high urgency.
    - Do not increase priority solely because
    - the requester is a VIP.
    - Do not invent business impacts.
    - If information is unclear, identify
    - the uncertainty.
    - Return valid JSON only.

    REQUIRED OUTPUT:

    {{
    "impact": 2,
    "urgency": 2,
    "plant_stopped": false,
    "security_exposure": false,
    "payroll_at_risk": false,
    "reasoning": "Brief explanation",
    "confidence": 0.85
    }}

    The values above are examples.
    Determine the actual values independently.
"""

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

    # Validate impact and urgency
    for field in ("impact", "urgency"):

        if (
            type(result.get(field)) is not int
            or result[field] not in (1, 2, 3)
        ):
            raise ValueError(
                f"Invalid {field} returned by model"
            )

    # Validate override flags
    for field in (
        "plant_stopped",
        "security_exposure",
        "payroll_at_risk"
    ):

        if type(result.get(field)) is not bool:
            raise ValueError(
                f"Invalid {field} returned by model"
            )

    confidence = result.get("confidence")

    if (
        type(confidence) not in (int, float)
        or not 0 <= confidence <= 1
    ):
        raise ValueError(
            "Invalid assessment confidence"
        )

    if not isinstance(result.get("reasoning"), str):
        raise ValueError(
            "Assessment reasoning is required"
        )

    return result
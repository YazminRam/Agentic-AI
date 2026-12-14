import json

from azure.identity import AzureCliCredential

from foundry_client import (
    MODEL_DEPLOYMENT,
    create_project_client,
    get_model_client
)


def assess_impact_urgency(ticket, incident_matches=None, employee=None, service=None):

    incident_matches = incident_matches or []

    # Only pass retrieved business context; never infer impact from role alone.
    employee_context = {
        key: (employee or {}).get(key)
        for key in ("department", "site", "region", "vip_flag", "board_flag")
    }
    service_context = {
        key: (service or {}).get(key)
        for key in ("service_id", "name", "criticality")
    }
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

    ADDITIONAL_TRIAGE_GUIDANCE:
    BUSINESS IMPACT CALIBRATION:
    
    1. Distinguish routine inconvenience from active
    disruption of essential work.
    
    2. Repeated interruptions that materially prevent
    an employee from completing normal work may
    justify medium impact, depending on context.
    
    3. Multiple workers unable to perform essential
    customer-facing tasks indicate significant impact.
    
    4. A critical service name, department, or VIP flag
    alone does not prove high impact.
    
    5. Degraded ERP performance is not automatically
    equivalent to a complete financial-system outage.
    
    6. Industrial monitoring alerts involving critical
    PLC gateways require careful assessment of
    operational risk. Do not assume production has
    stopped without supporting evidence.
    
    URGENCY CALIBRATION:

    1. User-reported priority is contextual evidence,
    not the final priority.

    2. Words such as urgent, critical, or ASAP do not
    independently establish urgency level 1.

    3. Distinguish complete work stoppage from degraded
    performance.

    4. A deadline several days away does not automatically
    establish immediate urgency.

    5. Explicit statements such as "not urgent" should
    be considered when consistent with the evidence.

    6. A request for privileged access may require
    mandatory approval even when its urgency is low.

    7. Multiple field workers blocked from customer work
    may justify elevated urgency.

    8. For a confirmed same-day deadline, assess whether
    the work is completely blocked or merely degraded.

    CONFIDENCE:

    Base confidence on the strength and consistency
    of evidence.

    Do not assign high confidence solely because
    the model produced a plausible explanation.

    If important evidence is missing or conflicting,
    report uncertainty and request human review
    when required by policy.

    TICKET SUBJECT:
    {ticket['subject']}

    TICKET DESCRIPTION:
    {ticket['description']}

    VERIFIED EMPLOYEE CONTEXT:
    {json.dumps(employee_context)}

    VERIFIED SERVICE CONTEXT:
    {json.dumps(service_context)}

    - Employee role or VIP status alone does not prove high impact.
    - Service criticality alone does not prove an outage.
    - Use only ticket-supported impact and deadline evidence.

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
    A confirmed major disruption affects a site,
    plant, department, or critical business process;
    more than 50 users are materially affected;
    or essential production or financial operations
    are stopped or severely impaired.

    Do not assign high impact solely because
    the requester works in Finance, the service
    is critical, or the ticket mentions month-end.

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

    Urgency measures how quickly action is needed,
    not how many people are affected.

    1 = High:
    A confirmed essential business process is stopped,
    a verified critical deadline is less than four
    hours away, or a high-risk operational condition
    requires immediate intervention.

    2 = Medium:
    Work is actively degraded or repeatedly interrupted,
    a meaningful near-term business deadline exists,
    or the issue materially interferes with essential
    work that cannot reasonably wait.

    3 = Low:
    The issue is routine, can reasonably wait,
    and has no demonstrated near-term
    operational consequences.

    CALIBRATION:

    - Do not assign Urgency 3 merely because only
    one person is affected.

    - Repeated disruption during active work generally
    warrants consideration of Urgency 2.

    - Do not assign Urgency 1 solely because the
    user reports P1/P2 or uses urgent language.

    - An incident candidate is supporting context,
    not proof that the ticket requires immediate
    intervention.

    - A deadline several days away does not
    automatically establish Urgency 1.

    - Privileged access requests require authorization
    regardless of their urgency.

    - If essential work is blocked, evaluate whether
    the blockage is complete, time-sensitive,
    and supported by evidence.

    FINAL IMPACT AND URGENCY CHECK:

    Before returning the assessment:

    1. If Impact = 3, verify that essential work is
    not materially blocked or repeatedly disrupted.

    2. If the ticket describes recurring interruption
    of active business work, consider whether
    Impact = 2 is better supported.

    3. If Urgency = 2 and multiple workers cannot
    perform essential customer-facing work,
    evaluate whether Urgency = 1 is justified.

    4. If a verified same-day deadline exists and
    the essential process is completely blocked,
    evaluate whether Urgency = 1 is justified.

    5. Do not assign P1 solely because a monitoring
    alert contains words such as CRITICAL or LOST.
    Evaluate the operational evidence.

    6. Do not increase impact or urgency merely to
    match a reported priority or service criticality.

    7. Explain the evidence supporting each
    assessment and acknowledge uncertainty.
    
    STRUCTURED MONITORING ALERTS:

    When a ticket contains monitoring metrics,
    evaluate the measured operational impact.

    Consider:
    - Number of affected sessions, users, or systems.
    - Severity of the measured degradation.
    - Whether the threshold is materially exceeded.
    - Duration of the condition.
    - Whether essential business operations are affected.

    A confirmed widespread service degradation
    may justify high impact even without a
    complete service outage.

    Urgency should reflect the need for intervention,
    not merely the presence of an alert.

    Do not assign P1 solely because the subject
    contains CRITICAL or MAJOR.

    If the alert reports widespread disruption
    but does not establish complete stoppage,
    evaluate whether high impact and medium
    urgency are supported.

    Do not invent affected-user counts or
    business consequences absent from the evidence.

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
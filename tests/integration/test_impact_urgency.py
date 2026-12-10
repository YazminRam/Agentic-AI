import json

from impact_urgency import assess_impact_urgency

from priority_engine import calculate_ticket_priority


test_ticket = {
    "ticket_id": "TEST-IMPACT-001",

    "subject": "Production line stopped",

    "description": (
        "The manufacturing production line "
        "has completely stopped due to an IT "
        "system failure. Operators cannot "
        "resume production."
    )
}


assessment = assess_impact_urgency(
    test_ticket
)

print("\nIMPACT AND URGENCY ASSESSMENT")

print(json.dumps(assessment, indent=2))


priority = calculate_ticket_priority(
    impact=assessment["impact"],
    urgency=assessment["urgency"],
    plant_stopped=assessment["plant_stopped"],
    security_exposure=assessment["security_exposure"],
    payroll_at_risk=assessment["payroll_at_risk"]
)

print("\nCALCULATED PRIORITY")

print(json.dumps(priority, indent=2))
import uuid
from types import SimpleNamespace
from unittest.mock import patch

from agent import (
    get_ticket,
    handle_unknown_service,
    send_ticket_notifications
)


# ==========================================
# TEST CONFIGURATION
# ==========================================

ticket_id = "TKT-1004"

print("\nUNKNOWN SERVICE GUARDRAIL TEST")
print("=" * 50)

# ==========================================
# STEP 1: RETRIEVE TICKET
# ==========================================

ticket = get_ticket(ticket_id)

if ticket is None:
    raise ValueError(
        f"Ticket {ticket_id} was not found"
    )

print("\nTicket:", ticket["ticket_id"])
print("Subject:", ticket["subject"])
print("Description:", ticket["description"])

# ==========================================
# STEP 2: SIMULATE AI CLASSIFICATION
# ==========================================

# This replaces the AI response for testing.
# Microsoft Foundry is NOT called.

classification = SimpleNamespace(
    category="Unknown",
    subcategory="unknown",
    service_id=None,
    confidence=0.65
)

print("\nSIMULATED AI CLASSIFICATION")
print("Category:", classification.category)
print("Subcategory:", classification.subcategory)
print("Service ID:", classification.service_id)
print("Confidence:", classification.confidence)

# ==========================================
# STEP 3: EXECUTE UNKNOWN SERVICE FALLBACK
# ==========================================

run_id = str(uuid.uuid4())

# Simulated impact and urgency assessment
mock_assessment = {
    "impact": 3,
    "urgency": 2,
    "confidence": 0.65,
    "reasoning": (
        "The affected service cannot be identified. "
        "Business impact and urgency require clarification."
    ),
    "plant_stopped": False,
    "security_exposure": False,
    "payroll_at_risk": False
}

# Replace the AI assessment during this test only
with patch(
    "agent.assess_impact_urgency",
    return_value=mock_assessment
):

    result = handle_unknown_service(
        ticket=ticket,
        classification=classification,
        run_id=run_id
    )

# ==========================================
# STEP 4: VERIFY GUARDRAILS
# ==========================================

print("\nVERIFYING GUARDRAILS")
print("=" * 50)

assert result["service_id"] is None, (
    "FAILED: Service should be unknown"
)

assert result["mandatory_review"] is True, (
    "FAILED: Mandatory review was not triggered"
)

assert result["resolver_group_id"] == "RG-SD-L1", (
    "FAILED: Incorrect fallback resolver group"
)

assert result.get("approval_id"), (
    "FAILED: Approval ID is missing"
)

print("SUCCESS: Unknown service detected")
print("SUCCESS: Mandatory review required")
print("SUCCESS: Fallback resolver group correct")
print("SUCCESS: Approval ID captured")

# ==========================================
# STEP 5: SIMULATE EMAIL NOTIFICATIONS
# ==========================================

print("\nTESTING EMAIL NOTIFICATIONS")
print("=" * 50)

notifications = send_ticket_notifications(
    ticket,
    result
)

print("\nNOTIFICATION RESULTS")
print(notifications)

assert notifications["dry_run"] is True
assert notifications["requester_status"] == "simulated"
assert notifications["reviewer_status"] == "simulated"
assert (
    notifications["assignment_status"]
    == "withheld_pending_review"
)

print("\nSUCCESS: UNKNOWN SERVICE TEST PASSED!")
import json

from agent_tools import submit_for_approval


ticket_id = "TEST-DUPLICATE-001"

proposed_action = {
    "action": "assign_ticket",
    "resolver_group_id": "RG-EXEC"
}

reasons = ["vip_board"]


# ==========================================
# FIRST SUBMISSION
# ==========================================

print("\nFIRST APPROVAL REQUEST")

first = submit_for_approval(
    ticket_id=ticket_id,
    proposed_action=proposed_action,
    reason=reasons
)

print(json.dumps(first, indent=2))


# ==========================================
# SECOND SUBMISSION
# ==========================================

print("\nSECOND APPROVAL REQUEST")

second = submit_for_approval(
    ticket_id=ticket_id,
    proposed_action=proposed_action,
    reason=reasons
)

print(json.dumps(second, indent=2))


# ==========================================
# VERIFY IDEMPOTENCY
# ==========================================

assert first["approval_id"] == second["approval_id"]

assert second["already_exists"] is True

print("\nSUCCESS: Duplicate approval prevented!")
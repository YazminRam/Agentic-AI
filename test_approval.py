import json
import uuid

from agent_tools import (
    submit_for_approval,
    log_agent_action
)


# ==========================================
# TEST CONTEXT
# ==========================================

run_id = str(uuid.uuid4())

ticket_id = "TKT-1007"


# ==========================================
# SUBMIT APPROVAL REQUEST
# ==========================================

approval = submit_for_approval(
    ticket_id=ticket_id,

    proposed_action={
        "action": "assign_ticket",
        "resolver_group_id": "RG-EXEC"
    },

    reason=[
        "vip_board"
    ]
)


print("\nAPPROVAL RESULT:")
print(json.dumps(approval, indent=2))


# ==========================================
# LOG THE APPROVAL REQUEST
# ==========================================

audit = log_agent_action(
    run_id=run_id,
    ticket_id=ticket_id,
    step="review",

    result={
        "tool": "submit_for_approval",
        "approval_id": approval["approval_id"],
        "status": approval["status"],
        "review_reasons": ["vip_board"]
    },

    confidence=None
)


print("\nAUDIT RESULT:")
print(json.dumps(audit, indent=2))
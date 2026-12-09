import json

from agent_tools import log_agent_action


result = log_agent_action(
    run_id="RUN-TEST-001",
    ticket_id="TKT-1007",
    step="context",
    result={
        "tool": "get_employee_context",
        "requester_id": "E10023",
        "status": "success"
    },
    confidence=None
)

print(json.dumps(result, indent=2))
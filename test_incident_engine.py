import json

from incident_engine import find_related_incidents

from agent_tools import get_employee_context


ticket = {
    "ticket_id": "TKT-1007",
    "subject": "VPN keeps dropping",
    "description": (
        "VPN keeps dropping every few minutes "
        "since this morning, can't stay connected "
        "to LedgerOne to finish month-end accruals."
    )
}

employee = get_employee_context("E10023")

matches = find_related_incidents(
    ticket=ticket,
    employee=employee,
    service_id="SVC-VPN"
)

print("\nINCIDENT CORRELATION RESULTS")
print("============================")

print(json.dumps(matches, indent=2))

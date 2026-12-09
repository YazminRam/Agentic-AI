import json

from similar_ticket_engine import find_similar_tickets


ticket = {
    "ticket_id": "TKT-1007",
    "subject": "VPN keeps dropping",
    "description": (
        "VPN keeps dropping every few minutes "
        "since this morning, can't stay connected "
        "to LedgerOne to finish month-end accruals."
    )
}


matches = find_similar_tickets(
    ticket=ticket,
    service_id="SVC-VPN",
    limit=5
)

print("\nSIMILAR HISTORICAL TICKETS")
print("==========================")

print(json.dumps(matches, indent=2))
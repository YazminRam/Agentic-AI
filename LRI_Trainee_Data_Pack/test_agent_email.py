from agent import get_ticket, send_ticket_notifications

# Synthetic ticket
ticket_id = "TKT-1007"

ticket = get_ticket(ticket_id)

if ticket is None:
    raise ValueError("Test ticket not found")

# Simulated triage result
result = {
    "ticket_id": ticket_id,
    "priority": "P1",
    "category": "Hardware",
    "subcategory": "Laptop",
    "service_id": "SVC-001",
    "resolver_group_id": "RG-SD-L1",
    "mandatory_review": True,
    "review_reasons": ["p1_p2"],
    "missing_info": [],
    "confidence": 0.95,
    "approval_id": "APR-TEST-001",
}

print("\nTESTING AGENT EMAIL INTEGRATION")

notification_result = send_ticket_notifications(
    ticket,
    result
)

print("\nNOTIFICATION RESULTS:")
print(notification_result)
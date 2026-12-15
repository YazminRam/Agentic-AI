from agent import (
    triage_ticket,
    get_ticket,
    send_ticket_notifications
)

ticket_id = "TKT-1007"

print("\nSTARTING FULL TRIAGE TEST")

# Run actual AI triage
result = triage_ticket(ticket_id)

if result is None:
    raise ValueError("Triage failed")

# Retrieve original ticket
ticket = get_ticket(ticket_id)

# Generate simulated notifications
notifications = send_ticket_notifications(
    ticket,
    result
)

print("\nFINAL TRIAGE RESULT")
print("Ticket:", result["ticket_id"])
print("Priority:", result["priority"])
print("Assignment Group:", result["resolver_group_id"])
print("Mandatory Review:", result["mandatory_review"])
print("Review Reasons:", result["review_reasons"])

print("\nEMAIL NOTIFICATIONS")
print(notifications)
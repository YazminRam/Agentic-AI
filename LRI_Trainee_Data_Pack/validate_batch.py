import json

with open("triage_output.json", encoding="utf-8") as file:
    results = json.load(file)

violations = []

for ticket in results:

    ticket_id = ticket["ticket_id"]
    priority = ticket.get("priority")
    category = str(ticket.get("category") or "").lower()
    service_id = ticket.get("service_id")
    mandatory_review = ticket.get("mandatory_review")

    notifications = ticket.get("email_notifications", {})

    # P1/P2 safeguard
    if priority in ("P1", "P2") and not mandatory_review:
        violations.append(
            f"{ticket_id}: High-priority review missing"
        )

    # Security safeguard
    if (
        category == "security"
        or service_id == "SVC-SEC"
    ) and not mandatory_review:
        violations.append(
            f"{ticket_id}: Security review missing"
        )

    # Unknown-service safeguard
    if service_id is None and not mandatory_review:
        violations.append(
            f"{ticket_id}: Unknown-service review missing"
        )

    # Notification safeguard
    if mandatory_review:

        if notifications.get("assignment_status") != (
            "withheld_pending_review"
        ):
            violations.append(
                f"{ticket_id}: Assignment notification not withheld"
            )

print("\nLRI BATCH VALIDATION")
print("=" * 50)

print("Tickets checked:", len(results))
print("Violations found:", len(violations))

if violations:

    for violation in violations:
        print("WARNING:", violation)

else:

    print("\nSUCCESS: All checked safeguards passed!")

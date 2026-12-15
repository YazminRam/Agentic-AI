from email_service import EmailService

# Create service in dry-run mode
email_service = EmailService(dry_run=True)

# Synthetic test ticket
ticket = {
    "number": "TKT-TEST-001",
    "requester_id": "EMP-1001",
    "priority": "P2",
    "category": "Hardware",
    "subcategory": "Laptop",
    "service_id": "SVC-001",
    "assignment_group": "RG-SD-L1",
    "short_description": "Laptop will not start",
    "missing_information": "None",
    "review_reason": "p1_p2",
    "confidence": 0.95
}

print("\nTESTING REQUESTER NOTIFICATION")

requester_result = email_service.notify_requester(ticket)

print("Requester simulation:", requester_result)

print("\nTESTING MANDATORY REVIEWER NOTIFICATION")

reviewer_result = email_service.notify_mandatory_reviewer(
    ticket
)

print("Reviewer simulation:", reviewer_result)
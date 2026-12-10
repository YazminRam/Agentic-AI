from agent_reasoning import classify_ticket


test_ticket = {
    "ticket_id": "TEST-CLASS-001",
    "subject": "Unable to connect to VPN",
    "description": (
        "I cannot connect to the corporate VPN "
        "from my laptop. My internet connection "
        "is working, but the VPN connection fails."
    )
}


print("\nTesting AI ticket classification...")

result = classify_ticket(test_ticket)

print("\nCLASSIFICATION RESULT")

print("Category:", result.category)
print("Subcategory:", result.subcategory)
print("Service:", result.service_id)
print("Confidence:", result.confidence)
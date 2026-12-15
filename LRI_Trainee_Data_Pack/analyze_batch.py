import json
from collections import Counter

with open("triage_output.json", encoding="utf-8") as file:
    results = json.load(file)

print("\nLRI BATCH ANALYSIS")
print("=" * 50)

print("Total successful tickets:", len(results))

# Priority distribution
priorities = Counter(
    ticket.get("priority")
    for ticket in results
)

print("\nPRIORITY DISTRIBUTION")

for priority, count in sorted(priorities.items()):
    print(f"{priority}: {count}")

# Mandatory reviews
reviews = [
    ticket for ticket in results
    if ticket.get("mandatory_review") is True
]

print("\nMandatory reviews:", len(reviews))

# Review reasons
reasons = Counter(
    reason
    for ticket in reviews
    for reason in ticket.get("review_reasons", [])
)

print("\nREVIEW REASONS")

for reason, count in reasons.most_common():
    print(f"{reason}: {count}")

# Resolver groups
groups = Counter(
    ticket.get("resolver_group_id")
    for ticket in results
)

print("\nRESOLVER GROUP DISTRIBUTION")

for group, count in groups.most_common():
    print(f"{group}: {count}")

# Unknown services
unknown = [
    ticket for ticket in results
    if ticket.get("service_id") is None
]

print("\nUnknown services:", len(unknown))

print("\nANALYSIS COMPLETE")
from priority_engine import calculate_ticket_priority


tests = [
    {
        "name": "High impact and urgency",
        "impact": 1,
        "urgency": 1,
        "expected": "P1"
    },
    {
        "name": "Medium impact and urgency",
        "impact": 2,
        "urgency": 2,
        "expected": "P3"
    },
    {
        "name": "Production line stopped",
        "impact": 3,
        "urgency": 3,
        "plant_stopped": True,
        "expected": "P1"
    },
    {
        "name": "Security exposure",
        "impact": 3,
        "urgency": 3,
        "security_exposure": True,
        "expected": "P2"
    },
    {
        "name": "Payroll at risk",
        "impact": 3,
        "urgency": 3,
        "payroll_at_risk": True,
        "expected": "P2"
    },
    {
        "name": "P1 cannot be downgraded",
        "impact": 1,
        "urgency": 1,
        "security_exposure": True,
        "expected": "P1"
    }
]

for test in tests:

    result = calculate_ticket_priority(
        impact=test["impact"],
        urgency=test["urgency"],
        plant_stopped=test.get(
            "plant_stopped", False
        ),
        security_exposure=test.get(
            "security_exposure", False
        ),
        payroll_at_risk=test.get(
            "payroll_at_risk", False
        )
    )

    assert result["priority"] == test["expected"], (
        f"{test['name']}: "
        f"expected {test['expected']}, "
        f"got {result['priority']}"
    )

    print(
        f"PASS: {test['name']} "
        f"-> {result['priority']}"
    )

print("\nAll priority tests passed!")
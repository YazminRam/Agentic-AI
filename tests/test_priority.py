import pytest

from priority_engine import calculate_ticket_priority


@pytest.mark.parametrize(
    "impact, urgency, expected",
    [
        (1, 1, "P1"),
        (1, 2, "P2"),
        (2, 1, "P2"),
        (2, 2, "P3"),
        (3, 3, "P4"),
    ]
)
def test_priority_matrix(impact, urgency, expected):

    result = calculate_ticket_priority(
        impact=impact,
        urgency=urgency
    )

    assert result["priority"] == expected


def test_production_stoppage_override():

    result = calculate_ticket_priority(
        impact=3,
        urgency=3,
        plant_stopped=True
    )

    assert result["priority"] == "P1"


def test_security_override():

    result = calculate_ticket_priority(
        impact=3,
        urgency=3,
        security_exposure=True
    )

    assert result["priority"] == "P2"


def test_payroll_override():

    result = calculate_ticket_priority(
        impact=3,
        urgency=3,
        payroll_at_risk=True
    )

    assert result["priority"] == "P2"


def test_override_cannot_lower_priority():

    result = calculate_ticket_priority(
        impact=1,
        urgency=1,
        security_exposure=True
    )

    assert result["priority"] == "P1"
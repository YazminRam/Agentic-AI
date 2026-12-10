import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

MATRIX_FILE = (
    BASE_DIR / "reference" / "priority_matrix.json"
)


def load_priority_matrix():

    with open(
        MATRIX_FILE,
        encoding="utf-8"
    ) as file:

        return json.load(file)


def calculate_ticket_priority(
    impact,
    urgency,
    plant_stopped=False,
    security_exposure=False,
    payroll_at_risk=False
):

    matrix = load_priority_matrix()

    if impact not in (1, 2, 3):
        raise ValueError("Impact must be 1, 2, or 3")

    if urgency not in (1, 2, 3):
        raise ValueError("Urgency must be 1, 2, or 3")

    priority = matrix["matrix"][
        str(impact)
    ][str(urgency)]

    overrides_applied = []

    if plant_stopped:

        priority = "P1"

        overrides_applied.append(
            "plant_production_line_stopped"
        )

    if security_exposure:

        if int(priority[1]) > 2:
            priority = "P2"

        overrides_applied.append(
            "security_confirmed_exposure_malware_or_lost_device"
        )

    if payroll_at_risk:

        if int(priority[1]) > 2:
            priority = "P2"

        overrides_applied.append(
            "payroll_run_at_risk"
        )

    return {
        "impact": impact,
        "urgency": urgency,
        "priority": priority,
        "overrides_applied": overrides_applied,
        "sla": matrix["sla"][priority]
    }
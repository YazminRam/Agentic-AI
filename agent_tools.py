import sqlite3
import json
import uuid

from datetime import datetime, timezone
from pathlib import Path

DB_PATH = "lri_helpdesk.db"

def parse_bool(value):
    if isinstance(value, bool):
        return value

    if isinstance(value, int) and value in (0, 1):
        return bool(value)

    if isinstance(value, str):
        normalized = value.strip().lower()

        if normalized in ("true", "1"):
            return True

        if normalized in ("false", "0"):
            return False

    raise ValueError(
        f"Invalid Boolean value: {value!r}"
    )

def get_employee_context(requester_id):

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.execute(
            """
            SELECT
                employee_id,
                name,
                title,
                department,
                site,
                region,
                manager_id,
                vip_flag,
                board_flag
            FROM employees
            WHERE employee_id = ?
            """,
            (requester_id,)
        )

        employee = cursor.fetchone()

        if employee is None:
            return {"error": "NOT_FOUND"}

        result = dict(employee)

        result["vip_flag"] = parse_bool(result["vip_flag"])
        result["board_flag"] = parse_bool(result["board_flag"])

        return result

    finally:
        conn.close()

# ==========================================
# AUDIT LOGGING
# ==========================================

AUDIT_FILE = Path(__file__).resolve().parent / "agent_audit.jsonl"


def log_agent_action(
    run_id,
    ticket_id,
    step,
    result,
    confidence=None
):
    """
    Record an agent action in the local audit log.
    """

    valid_steps = {
        "intake",
        "context",
        "triage",
        "policy",
        "action",
        "review"
    }

    if step not in valid_steps:
        raise ValueError(
            f"Invalid workflow step: {step}"
        )

    if not isinstance(result, dict):
        raise ValueError(
            "result must be a dictionary"
        )

    if confidence is not None:
        if isinstance(confidence, bool) or not isinstance(
            confidence, (int, float)
        ) or not 0 <= confidence <= 1:
            raise ValueError(
                "confidence must be between 0 and 1"
            )

    event_id = str(uuid.uuid4())

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    event = {
        "event_id": event_id,
        "timestamp_utc": timestamp,
        "run_id": run_id,
        "ticket_id": ticket_id,
        "step": step,
        "result": result,
        "confidence": confidence
    }

    with AUDIT_FILE.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(event) + "\n"
        )

    return {
        "ok": True,
        "event_id": event_id,
        "timestamp_utc": timestamp
    }


# ==========================================
# HUMAN APPROVAL QUEUE
# Prevent duplicate pending approvals
# ==========================================

APPROVAL_FILE = (
    Path(__file__).resolve().parent
    / "approval_queue.jsonl"
)


def submit_for_approval(
    ticket_id,
    proposed_action,
    reason
):
    """
    Submit a proposed action for human approval.

    If the ticket already has a pending
    approval, return the existing request.

    This function never executes the action.
    """

    # ======================================
    # VALIDATE INPUTS
    # ======================================

    if not isinstance(ticket_id, str) or not ticket_id.strip():
        raise ValueError("ticket_id is required")

    if not isinstance(proposed_action, dict):
        raise ValueError(
            "proposed_action must be a dictionary"
        )

    if not isinstance(reason, list) or not reason:
        raise ValueError(
            "reason must be a non-empty list"
        )

    if not all(
        isinstance(item, str) and item.strip()
        for item in reason
    ):
        raise ValueError(
            "All review reasons must be strings"
        )

    # ======================================
    # CHECK EXISTING APPROVALS
    # ======================================

    if APPROVAL_FILE.exists():

        with APPROVAL_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if not line.strip():
                    continue

                approval = json.loads(line)

                if (
                    approval.get("ticket_id") == ticket_id
                    and approval.get("status") == "pending"
                ):

                    # Never silently reuse an approval
                    # for a different proposed action.

                    if (
                        approval.get("proposed_action")
                        != proposed_action
                        or set(approval.get("reason", []))
                        != set(reason)
                    ):
                        raise ValueError(
                            "A pending approval already exists "
                            "with different action or reasons. "
                            "Manual review is required."
                        )

                    print(
                        "\nExisting pending approval found!"
                    )

                    return {
                        "ok": True,
                        "approval_id": approval["approval_id"],
                        "status": "pending",
                        "already_exists": True
                    }


    # ======================================
    # CREATE NEW APPROVAL
    # ======================================

    approval_id = (
        f"APR-{uuid.uuid4().hex[:12].upper()}"
    )

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    approval_record = {
        "approval_id": approval_id,
        "ticket_id": ticket_id,
        "proposed_action": proposed_action,
        "reason": reason,
        "status": "pending",
        "created_at_utc": timestamp
    }

    # ======================================
    # SAVE APPROVAL
    # ======================================

    with APPROVAL_FILE.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(approval_record) + "\n"
        )

    return {
        "ok": True,
        "approval_id": approval_id,
        "status": "pending",
        "already_exists": False
    }

# ==========================================
# RESET TEST APPROVAL QUEUE
# ==========================================

def reset_test_approval_queue():

    if not APPROVAL_FILE.exists():
        return

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    archive_file = (
        APPROVAL_FILE.parent
        / f"approval_queue_archive_{timestamp}.jsonl"
    )

    APPROVAL_FILE.rename(archive_file)

    print(
        "Previous approval queue archived:",
        archive_file.name
    )

if __name__ == "__main__":


    import json

    result = get_employee_context("E10023")

    print(json.dumps(result, indent=2))
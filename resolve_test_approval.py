import json
from pathlib import Path
from datetime import datetime, timezone


APPROVAL_FILE = Path("approval_queue.jsonl")


def resolve_test_approval(ticket_id):

    if not APPROVAL_FILE.exists():
        print("No approval queue found.")
        return

    records = []

    for line in APPROVAL_FILE.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        record = json.loads(line)

        if (
            record.get("ticket_id") == ticket_id
            and record.get("status") == "pending"
        ):

            record["status"] = "superseded"

            record["resolution_reason"] = (
                "Superseded during integration testing "
                "after priority and routing updates."
            )

            record["resolved_at_utc"] = (
                datetime.now(
                    timezone.utc
                ).isoformat()
            )

        records.append(record)

    # Preserve a backup before rewriting
    backup_file = APPROVAL_FILE.with_suffix(
        ".jsonl.bak"
    )

    backup_file.write_bytes(
        APPROVAL_FILE.read_bytes()
    )

    with APPROVAL_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        for record in records:

            file.write(
                json.dumps(record) + "\n"
            )

    print(
        f"Existing pending test approvals "
        f"for {ticket_id} marked as superseded."
    )


resolve_test_approval("TKT-1009")
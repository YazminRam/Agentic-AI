import json
from pathlib import Path

approval_file = Path("approval_queue.jsonl")

ticket_id = "TKT-1009"

if approval_file.exists():

    with approval_file.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            approval = json.loads(line)

            if approval.get("ticket_id") == ticket_id:

                print(json.dumps(
                    approval,
                    indent=2
                ))
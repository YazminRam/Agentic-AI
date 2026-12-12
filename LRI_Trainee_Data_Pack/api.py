
import json
import sqlite3
import traceback
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agent import triage_ticket


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "lri_helpdesk.db"

# Prevent two batch runs from starting at the same time.
batch_lock = Lock()

app = FastAPI(title="LRI Helpdesk API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "LRI Helpdesk API is running"
    }


@app.get("/api/tickets")
def get_tickets():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                t.ticket_id,
                t.created_utc,
                t.channel,
                t.requester_id,
                t.subject,
                t.description,
                t.reported_priority,
                t.site,
                t.attachments_note,
                r.output_json AS triage_result,
                r.status AS triage_status
            FROM tickets_inbox AS t
            LEFT JOIN triage_results AS r
                ON t.ticket_id = r.ticket_id
            ORDER BY t.created_utc DESC
        """).fetchall()

    tickets = []

    for row in rows:
        ticket = dict(row)

        if ticket["triage_result"]:
            try:
                ticket["triage_result"] = json.loads(
                    ticket["triage_result"]
                )
            except json.JSONDecodeError:
                ticket["triage_result"] = None

        tickets.append(ticket)

    return {
        "count": len(tickets),
        "tickets": tickets
    }


@app.post("/api/tickets/{ticket_id}/triage")
def run_ticket_triage(ticket_id: str):
    with get_connection() as connection:
        ticket = connection.execute(
            """
            SELECT ticket_id
            FROM tickets_inbox
            WHERE ticket_id = ?
            """,
            (ticket_id,)
        ).fetchone()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found."
        )

    try:
        result = triage_ticket(ticket_id)

    except Exception as error:
        print(
            f"\nTRIAGE ERROR for {ticket_id}: "
            f"{type(error).__name__}: {error}",
            flush=True
        )
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="The AI agent could not triage this ticket."
        ) from error

    if result is None:
        raise HTTPException(
            status_code=422,
            detail=(
                "The agent could not triage this ticket. "
                "Check the ticket source data and employee record."
            )
        )

    status = (
        "pending"
        if result.get("mandatory_review") is True
        else "processed"
    )

    output_json = json.dumps(result, ensure_ascii=False)
    updated_utc = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO triage_results (
                ticket_id,
                run_id,
                output_json,
                status,
                updated_utc
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(ticket_id)
            DO UPDATE SET
                output_json = excluded.output_json,
                status = excluded.status,
                updated_utc = excluded.updated_utc
            """,
            (
                ticket_id,
                None,
                output_json,
                status,
                updated_utc
            )
        )

    return {
        "ticket_id": ticket_id,
        "status": status,
        "triage_result": result
    }


@app.post("/api/tickets/triage-unprocessed")
def triage_unprocessed_tickets():
    if not batch_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="A batch triage run is already in progress."
        )

    try:
        # Only select tickets that do not already have a triage result.
        with get_connection() as connection:
            tickets = connection.execute(
                """
                SELECT t.ticket_id
                FROM tickets_inbox AS t
                LEFT JOIN triage_results AS r
                    ON t.ticket_id = r.ticket_id
                WHERE r.ticket_id IS NULL
                ORDER BY t.created_utc ASC
                """
            ).fetchall()

        ticket_ids = [row["ticket_id"] for row in tickets]

        processed = []
        pending_review = []
        failed = []

        print(
            f"Starting batch triage for {len(ticket_ids)} unprocessed tickets.",
            flush=True
        )

        for ticket_id in ticket_ids:
            print(f"Triaging {ticket_id}...", flush=True)

            try:
                result = triage_ticket(ticket_id)

                if result is None:
                    failed.append({
                        "ticket_id": ticket_id,
                        "error": "The agent returned no result."
                    })
                    continue

                status = (
                    "pending"
                    if result.get("mandatory_review") is True
                    else "processed"
                )

                output_json = json.dumps(
                    result,
                    ensure_ascii=False
                )
                updated_utc = datetime.now(timezone.utc).isoformat()

                with get_connection() as connection:
                    connection.execute(
                        """
                        INSERT INTO triage_results (
                            ticket_id,
                            run_id,
                            output_json,
                            status,
                            updated_utc
                        )
                        VALUES (?, ?, ?, ?, ?)

                        ON CONFLICT(ticket_id)
                        DO UPDATE SET
                            output_json = excluded.output_json,
                            status = excluded.status,
                            updated_utc = excluded.updated_utc
                        """,
                        (
                            ticket_id,
                            None,
                            output_json,
                            status,
                            updated_utc
                        )
                    )

                if status == "pending":
                    pending_review.append({
                        "ticket_id": ticket_id,
                        "review_reasons": result.get(
                            "review_reasons", []
                        )
                    })
                else:
                    processed.append(ticket_id)

                print(
                    f"Finished {ticket_id}: {status}",
                    flush=True
                )

            except Exception as error:
                print(
                    f"TRIAGE ERROR for {ticket_id}: "
                    f"{type(error).__name__}: {error}",
                    flush=True
                )
                traceback.print_exc()

                failed.append({
                    "ticket_id": ticket_id,
                    "error": f"{type(error).__name__}: {error}"
                })

        return {
            "message": "Batch triage finished.",
            "total_attempted": len(ticket_ids),
            "processed_count": len(processed),
            "pending_review_count": len(pending_review),
            "failed_count": len(failed),
            "processed_tickets": processed,
            "pending_review_tickets": pending_review,
            "failed_tickets": failed
        }

    finally:
        batch_lock.release()

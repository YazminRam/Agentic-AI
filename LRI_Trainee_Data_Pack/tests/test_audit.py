import json
import uuid

import pytest

import agent_tools


@pytest.fixture
def temporary_audit_file(tmp_path, monkeypatch):

    audit_file = tmp_path / "test_agent_audit.jsonl"

    monkeypatch.setattr(
        agent_tools,
        "AUDIT_FILE",
        audit_file
    )

    return audit_file


def test_audit_event_created(temporary_audit_file):

    result = agent_tools.log_agent_action(
        run_id=str(uuid.uuid4()),
        ticket_id="TEST-AUDIT-001",
        step="context",
        result={
            "tool": "get_employee_context",
            "status": "success"
        },
        confidence=0.95
    )

    assert result["ok"] is True

    assert "event_id" in result

    assert temporary_audit_file.exists()


def test_audit_event_contents(temporary_audit_file):

    run_id = str(uuid.uuid4())

    agent_tools.log_agent_action(
        run_id=run_id,
        ticket_id="TEST-AUDIT-002",
        step="triage",
        result={
            "action": "priority_calculation",
            "priority": "P2"
        },
        confidence=0.88
    )

    records = [
        json.loads(line)
        for line in temporary_audit_file.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(records) == 1

    record = records[0]

    assert record["run_id"] == run_id

    assert record["ticket_id"] == "TEST-AUDIT-002"

    assert record["step"] == "triage"

    assert record["confidence"] == 0.88


def test_invalid_audit_step_rejected(
    temporary_audit_file
):

    with pytest.raises(ValueError):

        agent_tools.log_agent_action(
            run_id="TEST-RUN",
            ticket_id="TEST-AUDIT-003",
            step="invalid_step",
            result={"status": "test"}
        )


def test_invalid_confidence_rejected(
    temporary_audit_file
):

    with pytest.raises(ValueError):

        agent_tools.log_agent_action(
            run_id="TEST-RUN",
            ticket_id="TEST-AUDIT-004",
            step="triage",
            result={"status": "test"},
            confidence=1.5
        )
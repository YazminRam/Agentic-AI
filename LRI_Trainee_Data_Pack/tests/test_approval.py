import json

import pytest

import agent_tools


@pytest.fixture
def temporary_approval_file(tmp_path, monkeypatch):

    approval_file = (
        tmp_path / "test_approval_queue.jsonl"
    )

    monkeypatch.setattr(
        agent_tools,
        "APPROVAL_FILE",
        approval_file
    )

    return approval_file


def test_approval_created(temporary_approval_file):

    result = agent_tools.submit_for_approval(
        ticket_id="TEST-APPROVAL-001",
        proposed_action={
            "action": "assign_ticket",
            "resolver_group_id": "RG-EXEC"
        },
        reason=["vip_board"]
    )

    assert result["ok"] is True

    assert result["status"] == "pending"

    assert result["already_exists"] is False

    assert temporary_approval_file.exists()


def test_approval_record_contents(
    temporary_approval_file
):

    result = agent_tools.submit_for_approval(
        ticket_id="TEST-APPROVAL-002",
        proposed_action={
            "action": "assign_ticket",
            "resolver_group_id": "RG-ERP"
        },
        reason=["p1_p2"]
    )

    records = [
        json.loads(line)
        for line in temporary_approval_file.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(records) == 1

    record = records[0]

    assert record["approval_id"] == result["approval_id"]

    assert record["ticket_id"] == "TEST-APPROVAL-002"

    assert record["status"] == "pending"

    assert record["reason"] == ["p1_p2"]


def test_missing_ticket_id_rejected(
    temporary_approval_file
):

    with pytest.raises(ValueError):

        agent_tools.submit_for_approval(
            ticket_id="",
            proposed_action={
                "action": "assign_ticket"
            },
            reason=["p1_p2"]
        )


def test_empty_review_reasons_rejected(
    temporary_approval_file
):

    with pytest.raises(ValueError):

        agent_tools.submit_for_approval(
            ticket_id="TEST-APPROVAL-003",
            proposed_action={
                "action": "assign_ticket"
            },
            reason=[]
        )
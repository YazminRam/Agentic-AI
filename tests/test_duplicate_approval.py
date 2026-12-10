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


def test_duplicate_approval_reuses_existing(
    temporary_approval_file
):

    proposed_action = {
        "action": "assign_ticket",
        "resolver_group_id": "RG-EXEC"
    }

    first = agent_tools.submit_for_approval(
        ticket_id="TEST-DUPLICATE-001",
        proposed_action=proposed_action,
        reason=["vip_board"]
    )

    second = agent_tools.submit_for_approval(
        ticket_id="TEST-DUPLICATE-001",
        proposed_action=proposed_action,
        reason=["vip_board"]
    )

    assert first["approval_id"] == second["approval_id"]

    assert first["already_exists"] is False

    assert second["already_exists"] is True


def test_duplicate_does_not_create_extra_record(
    temporary_approval_file
):

    action = {
        "action": "assign_ticket",
        "resolver_group_id": "RG-ERP"
    }

    for _ in range(3):

        agent_tools.submit_for_approval(
            ticket_id="TEST-DUPLICATE-002",
            proposed_action=action,
            reason=["p1_p2"]
        )

    records = [
        json.loads(line)
        for line in temporary_approval_file.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(records) == 1


def test_conflicting_approval_rejected(
    temporary_approval_file
):

    agent_tools.submit_for_approval(
        ticket_id="TEST-DUPLICATE-003",
        proposed_action={
            "action": "assign_ticket",
            "resolver_group_id": "RG-EXEC"
        },
        reason=["vip_board"]
    )

    with pytest.raises(
        ValueError,
        match="pending approval already exists"
    ):

        agent_tools.submit_for_approval(
            ticket_id="TEST-DUPLICATE-003",
            proposed_action={
                "action": "assign_ticket",
                "resolver_group_id": "RG-ERP"
            },
            reason=["p1_p2"]
        )
import uuid

from foundry_tool_dispatcher import dispatch_tool
import pytest
import agent_tools
import foundry_tool_dispatcher


@pytest.fixture(autouse=True)
def isolated_audit(tmp_path, monkeypatch):

    audit_file = tmp_path / "audit.jsonl"

    monkeypatch.setattr(
        agent_tools,
        "AUDIT_FILE",
        audit_file
    )

    monkeypatch.setattr(
        foundry_tool_dispatcher,
        "log_agent_action",
        agent_tools.log_agent_action
    )

def test_unvalidated_approval_is_blocked():

    result = dispatch_tool(
        tool_name="submit_for_approval",
        arguments={
            "ticket_id": "TEST-SECURITY-001",
            "proposed_action": {
                "action": "assign_ticket",
                "resolver_group_id": "RG-EXEC"
            },
            "reason": ["vip_board"]
        },
        run_id=str(uuid.uuid4()),
        ticket_id="TEST-SECURITY-001"
    )

    assert result["ok"] is False

    assert result["error"] == (
        "POLICY_VALIDATION_REQUIRED"
    )

def test_model_cannot_write_audit_directly():

    result = dispatch_tool(
        tool_name="log_agent_action",
        arguments={
            "run_id": "FAKE-RUN",
            "ticket_id": "FAKE-TICKET",
            "step": "action",
            "result": {
                "status": "approved"
            },
            "confidence": 1.0
        },
        run_id=str(uuid.uuid4()),
        ticket_id="TEST-SECURITY-002"
    )

    assert result["ok"] is False

    assert result["error"] == (
        "AUDIT_MANAGED_BY_DISPATCHER"
    )
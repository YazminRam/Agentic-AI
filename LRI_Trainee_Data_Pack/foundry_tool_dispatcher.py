# ==========================================
# LRI FOUNDRY TOOL DISPATCHER
# ==========================================

import json
import uuid

from agent_tools import (
    get_employee_context,
    log_agent_action,
    submit_for_approval
)

from foundry_tool_adapters import (
    search_knowledge_base_adapter,
    get_active_incidents_adapter,
    find_similar_tickets_adapter
)

from knowledge_engine import search_knowledge_base
from similar_ticket_engine import find_similar_tickets
from incident_engine import find_related_incidents


# ==========================================
# APPROVED TOOL FUNCTIONS
# ==========================================

TOOL_FUNCTIONS = {
    "get_employee_context": get_employee_context,

    "search_knowledge_base": (
        search_knowledge_base_adapter
    ),

    "find_similar_tickets": (
        find_similar_tickets_adapter
    ),

    "get_active_incidents": (
        get_active_incidents_adapter
    )
}


# ==========================================
# TOOL DISPATCHER
# ==========================================

def dispatch_tool(
    tool_name,
    arguments,
    run_id,
    ticket_id
):
    """
    Execute an approved Foundry function.

    Audit every execution attempt.

    Approval submissions and audit logging
    are handled separately from read-only
    retrieval functions.
    """

    print(f"\nExecuting tool: {tool_name}")

    # Prevent the model from changing
    # the trusted ticket or run identity.
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be an object")

    if tool_name == "log_agent_action":
        return {
            "ok": False,
            "error": "AUDIT_MANAGED_BY_DISPATCHER",
            "message": (
                "Audit events are recorded automatically "
                "using trusted application context."
            )
        }

    try:

        if tool_name == "submit_for_approval":

            # Approval reasons must be determined
            # by trusted policy logic, not the model.
            result = {
                "ok": False,
                "error": "POLICY_VALIDATION_REQUIRED",
                "message": (
                    "Approval submission must be performed "
                    "by the policy-controlled orchestrator."
                )
            }

        elif tool_name in TOOL_FUNCTIONS:

            function = TOOL_FUNCTIONS[tool_name]

            result = function(**arguments)

        else:

            result = {
                "ok": False,
                "error": "UNKNOWN_TOOL",
                "message": f"Unsupported tool: {tool_name}"
            }

    except Exception as error:

        result = {
            "ok": False,
            "error": "TOOL_EXECUTION_FAILED",
            "error_type": type(error).__name__
        }

    # ======================================
    # AUTOMATIC AUDIT LOGGING
    # ======================================

    try:

        audit = log_agent_action(
            run_id=run_id,
            ticket_id=ticket_id,
            step="context",
            result={
                "tool": tool_name,
                "status": (
                    "failed"
                    if (
                        isinstance(result, dict)
                        and result.get("ok") is False
                    )
                    else "completed"
                )
            },
            confidence=None
        )

        print("Audit recorded:", audit["event_id"])

    except Exception as error:

        # Fail closed if audit logging fails.
        raise RuntimeError(
            "Tool audit logging failed"
        ) from error

    return result

# ==========================================
# TRUSTED APPROVAL EXECUTION
# ==========================================

def submit_validated_approval(
    ticket_id,
    proposed_action,
    review_reasons,
    run_id,
    mandatory_review
):
    """
    Submit an approval after trusted policy
    evaluation has determined review is required.
    """

    if mandatory_review is not True:
        raise ValueError(
            "Approval submission requires "
            "a validated mandatory-review decision."
        )

    if not review_reasons:
        raise ValueError(
            "At least one review reason is required."
        )

    if proposed_action.get("action") != "assign_ticket":
        raise ValueError(
            "Unsupported proposed action."
        )

    result = submit_for_approval(
        ticket_id=ticket_id,
        proposed_action=proposed_action,
        reason=review_reasons
    )

    log_agent_action(
        run_id=run_id,
        ticket_id=ticket_id,
        step="review",
        result={
            "tool": "submit_for_approval",
            "approval_id": result["approval_id"],
            "status": result["status"],
            "already_exists": result["already_exists"],
            "review_reasons": review_reasons
        },
        confidence=None
    )

    return result
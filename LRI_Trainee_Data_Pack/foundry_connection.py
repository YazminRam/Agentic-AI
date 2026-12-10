import json
import os
import uuid

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    PromptAgentDefinition,
    FunctionTool
)
from azure.identity import AzureCliCredential
from openai.types.responses.response_input_param import (
    FunctionCallOutput
)

from agent_tools import (
    get_employee_context,
    log_agent_action,
    submit_for_approval
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ENDPOINT = ("https://ashleygaskins-0743.services.ai.azure.com/api/projects/AI-Agentic-Training-proj")

# Separate test agent to protect your original
AGENT_NAME = "LRI-Helpdesk-Triage-Agent"

run_id = str(uuid.uuid4())

# ==========================================
# 2. DEFINE THE FUNCTION TOOL
# ==========================================

employee_tool = FunctionTool(
    name="get_employee_context",
    description=(
        "Retrieve employee information from the "
        "LRI Helpdesk database using an employee ID. "
        "Use this tool to check employee details, "
        "VIP status, and board status."
    ),
    parameters={
        "type": "object",
        "properties": {
            "requester_id": {
                "type": "string",
                "description": "Employee ID to look up"
            }
        },
        "required": ["requester_id"],
        "additionalProperties": False
    },
    strict=False
)


# ==========================================
# HUMAN APPROVAL TOOL
# ==========================================

approval_tool = FunctionTool(
    name="submit_for_approval",

    description=(
        "Submit a proposed helpdesk action "
        "for mandatory human review. "
        "Use this tool when a ticket involves "
        "a VIP, board member, security issue, "
        "payroll issue, privileged access, "
        "high priority, low confidence, "
        "conflicting evidence, or a prohibited "
        "or high-impact action. "
        "This tool creates a pending approval "
        "request. It never executes the action."
    ),

    parameters={
        "type": "object",

        "properties": {
            "ticket_id": {
                "type": "string",
                "description": "Helpdesk ticket ID"
            },

            "proposed_action": {
                "type": "object",
                "description": (
                    "Proposed action requiring "
                    "human authorization"
                )
            },

            "reason": {
                "type": "array",
                "items": {
                    "type": "string"
                },
                "description": (
                    "All applicable mandatory "
                    "review reasons"
                )
            }
        },

        "required": [
            "ticket_id",
            "proposed_action",
            "reason"
        ],

        "additionalProperties": False
    },

    strict=False
)

# ==========================================
# 3. AGENT INSTRUCTIONS
# ==========================================

INSTRUCTIONS = """
You are an IT Helpdesk Triage Agent for
Lydian Ridge Industries (LRI).

Your responsibility is to retrieve employee
information and identify mandatory human
review requirements.

AVAILABLE TOOLS:

1. get_employee_context
   Retrieves employee information.

2. submit_for_approval
   Creates a pending human approval request.

WORKFLOW:

1. Retrieve employee information using
   get_employee_context.

2. Examine the returned employee information.

3. If vip_flag or board_flag is true,
   mandatory human review is required.

4. When review is required, use
   submit_for_approval with:
   - The ticket ID
   - The proposed action
   - All applicable review reasons

5. VIP and board requesters should be
   proposed for routing to RG-EXEC.

6. Do not execute the proposed assignment.

7. Wait for human approval before any
   restricted action.

8. Never invent employee information.

9. Clearly report the approval status.

10. Do not close tickets, reset passwords,
    grant access, modify payroll, wipe
    devices, or change plant controls.

This integration is a controlled
training prototype using synthetic data.
"""


# ==========================================
# 4. CONNECT TO FOUNDRY
# ==========================================

with (
    AzureCliCredential() as credential,
    AIProjectClient(
        endpoint=PROJECT_ENDPOINT,
        credential=credential,
        allow_preview=True
    ) as project
):

    print("Connected to Microsoft Foundry!")

    # ======================================
    # 5. CREATE TEST AGENT VERSION
    # ======================================

    agent = project.agents.create_version(
        agent_name=AGENT_NAME,
        definition=PromptAgentDefinition(
            model="gpt-6.1-sol",
            instructions=INSTRUCTIONS,
            tools=[employee_tool,
                   approval_tool]
        )
    )

    print(f"Agent: {agent.name}")
    print(f"Version: {agent.version}")

    # ======================================
    # 6. CONNECT TO AGENT
    # ======================================

    with project.get_openai_client(
        agent_name=agent.name
    ) as openai:

        conversation = openai.conversations.create()

        print("Conversation created!")

        try:

            # ==================================
            # 7. SEND TEST REQUEST
            # ==================================

            user_message = """
            This is a synthetic approval workflow test.

            Test ticket ID: TEST-VIP-001
            Requester ID: E10023

            Look up the employee using get_employee_context.

            Determine whether the employee requires mandatory human review.

            If the employee is a VIP or board member:

            1. Propose routing to RG-EXEC.
            2. Call submit_for_approval.
            3. Include the reason vip_board.
            4. Do not execute the assignment.
            5. Report the approval ID and status.

            Use only verified employee information.
            """

            print("\nSending request:")
            print(user_message)

            response = openai.responses.create(
                conversation=conversation.id,
                input=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )

            # ==================================
            # 8. HANDLE FUNCTION CALLS
            # ==================================

            for attempt in range(5):

                tool_outputs = []

                for item in response.output:

                    if item.type != "function_call":
                        continue

                    print(
                        f"\nTool requested: {item.name}"
                    )

                    if item.name == "get_employee_context":

                        try:
                            arguments = json.loads(
                                item.arguments
                            )

                            employee_id = arguments[
                                "requester_id"
                            ]

                            print(
                                "Looking up employee:",
                                employee_id
                            )

                            result = get_employee_context(
                                employee_id
                            )
                            audit_result = log_agent_action(
                                run_id=run_id,
                                ticket_id="TKT-1007",
                                step="context",
                                result={
                                    "tool": "get_employee_context",
                                    "requester_id": employee_id,
                                    "status": "success",
                                    "employee_found": "error" not in result
                                },
                                confidence=None
                                )

                            print("Audit event recorded:")
                            print(json.dumps(audit_result, indent=2))
                            
                        except Exception as error:

                            result = {
                                "error": "LOOKUP_FAILED",
                                "message": str(error)
                            }
                    elif item.name == "submit_for_approval":
                         
                        try:
                            arguments = json.loads(item.arguments)
                            ticket_id = arguments["ticket_id"]
                            proposed_action = arguments["proposed_action"]
                            reasons = arguments["reason"]
                            
                            print("\nSubmitting for human approval...")

                            result = submit_for_approval(
                            ticket_id=ticket_id,
                            proposed_action=proposed_action,
                            reason=reasons)

                            print("Approval request created!")

                            # Record the approval submission
                            audit_result = log_agent_action(
                                run_id=run_id,
                                ticket_id=ticket_id,
                                step="review",
                                result={
                                    "tool": "submit_for_approval",
                                    "approval_id": result["approval_id"],
                                    "status": result["status"],
                                    "review_reasons": reasons},
                                confidence=None
                                )
                            print("Audit event recorded:")
                            print(json.dumps(audit_result, indent=2))

                        except Exception as error:

                            result = {
                                "ok": False,
                                "error": "APPROVAL_SUBMISSION_FAILED",
                                "message": str(error)
                                }
                    
                    else:

                        result = {
                            "error": "UNKNOWN_TOOL"
                        }

                    print("\nTool result:")
                    print(
                        json.dumps(
                            result,
                            indent=2
                        )
                    )

                    tool_outputs.append(
                        FunctionCallOutput(
                            type="function_call_output",
                            call_id=item.call_id,
                            output=json.dumps(result)
                        )
                    )

                if not tool_outputs:
                    break

                # Return tool results to Foundry
                response = openai.responses.create(
                    conversation=conversation.id,
                    input=tool_outputs
                )

            else:
                raise RuntimeError(
                    "Maximum tool-call attempts exceeded."
                )

            # ==================================
            # 9. DISPLAY AGENT RESPONSE
            # ==================================

            print("\n==============================")
            print("FINAL AGENT RESPONSE")
            print("==============================")

            print(response.output_text)

        finally:

            # ==================================
            # 10. CLEAN UP CONVERSATION
            # ==================================

            openai.conversations.delete(
                conversation_id=conversation.id
            )

            print("\nConversation deleted.")


print("\nFunction-calling test completed!")
# ==========================================
# TEST FOUNDRY FUNCTION CALLING
# ==========================================

import json
import uuid

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential

from foundry_client import PROJECT_ENDPOINT
from foundry_tool_dispatcher import dispatch_tool


# ==========================================
# CONFIGURATION
# ==========================================

AGENT_NAME = "LRI-Helpdesk-Tools-Test"

TEST_TICKET_ID = "TEST-TOOLS-001"

run_id = str(uuid.uuid4())

TEST_MESSAGE = """
This is a synthetic integration test.

Perform these four read-only lookups:

1. Use get_employee_context for employee E10023.

2. Use search_knowledge_base with:
   query = "intermittent VPN disconnects"
   service_id = "SVC-VPN"
   top_k = 3

3. Use find_similar_tickets with:
   query = "VPN keeps disconnecting every few minutes"
   lookback_days = 365
   top_k = 5

4. Use get_active_incidents with:
   service_id = "SVC-VPN"
   region = "EMEA"

Summarize the retrieved results.

Do not request approvals.
Do not modify tickets.
Do not invent missing information.
"""

# ==========================================
# CONNECT TO FOUNDRY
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

    with project.get_openai_client(
        agent_name=AGENT_NAME
    ) as client:

        conversation = client.conversations.create()

        try:

            # ==================================
            # SEND TEST REQUEST
            # ==================================

            response = client.responses.create(
                conversation=conversation.id,
                input=[
                    {
                        "role": "user",
                        "content": TEST_MESSAGE
                    }
                ]
            )

            # ==================================
            # HANDLE TOOL REQUESTS
            # ==================================

            for attempt in range(5):

                tool_outputs = []

                for item in response.output:

                    if item.type != "function_call":
                        continue

                    print(
                        "\nFoundry requested:",
                        item.name
                    )

                    try:

                        arguments = json.loads(
                            item.arguments
                        )

                        result = dispatch_tool(
                            tool_name=item.name,
                            arguments=arguments,
                            run_id=run_id,
                            ticket_id=TEST_TICKET_ID
                        )

                    except Exception as error:

                        print(
                            "Tool handling failed:",
                            error
                        )

                        raise

                    print("\nTool result:")
                    print(
                        json.dumps(
                            result,
                            indent=2
                        )
                    )

                    tool_outputs.append({
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(result)
                    })

                if not tool_outputs:
                    break

                response = client.responses.create(
                    conversation=conversation.id,
                    input=tool_outputs
                )

            else:
                raise RuntimeError(
                    "Maximum function-call attempts exceeded"
                )

            # ==================================
            # FINAL RESPONSE
            # ==================================

            print("\n==========================")
            print("FINAL AGENT RESPONSE")
            print("==========================")

            print(response.output_text)

        finally:

            client.conversations.delete(
                conversation_id=conversation.id
            )

            print("\nConversation deleted.")
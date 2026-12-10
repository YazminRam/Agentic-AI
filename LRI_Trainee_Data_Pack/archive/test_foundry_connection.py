from azure.identity import AzureCliCredential
from azure.ai.projects import AIProjectClient

# ==========================================
# 1. FOUNDRY CONFIGURATION
# ==========================================

endpoint = "https://ashleygaskins-0743.services.ai.azure.com/api/projects/AI-Agentic-Training-proj"

agent_name = "LRI-Helpdesk-Function-Test"

user_message = "Hello! Can you confirm that you are connected?"


# ==========================================
# 2. CONNECT TO FOUNDRY
# ==========================================

with (
    AzureCliCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True,
    ) as project_client,
):

    print("Connected to Microsoft Foundry!")

    # Connect to your EXISTING agent
    openai_client = project_client.get_openai_client(
        agent_name=agent_name
    )

    # Create a conversation
    conversation = openai_client.conversations.create()

    print("Conversation created!")

    try:

        # ==========================================
        # 3. SEND TEST MESSAGE
        # ==========================================

        response = openai_client.responses.create(
            conversation=conversation.id,
            input=[
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )

        # ==========================================
        # 4. DISPLAY RESPONSE
        # ==========================================

        print("\n================================")
        print("AGENT RESPONSE")
        print("================================")

        print(response.output_text)

    finally:
        openai_client.conversations.delete(
            conversation_id=conversation.id
        )
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import AzureCliCredential

from foundry_tool_registry import FOUNDRY_TOOLS
from foundry_client import PROJECT_ENDPOINT


TEST_AGENT_NAME = "LRI-Helpdesk-Tools-Test"

MODEL_DEPLOYMENT = "gpt-6.1-sol"


INSTRUCTIONS = """
You are an IT Helpdesk Triage Agent for
Lydian Ridge Industries (LRI).

You have access to six function tools.

Use the appropriate tools to retrieve
employee information, search knowledge,
find related tickets and incidents,
record audit events, and submit actions
for human approval.

Never invent tool results.

Never treat an incident candidate as
a confirmed incident link.

Do not execute restricted ticket actions.

Human approval is mandatory when
required by LRI policy.

This is a synthetic training prototype.
"""


with (
    AzureCliCredential() as credential,
    AIProjectClient(
        endpoint=PROJECT_ENDPOINT,
        credential=credential,
        allow_preview=True
    ) as project
):

    print("Connected to Microsoft Foundry!")

    agent = project.agents.create_version(
        agent_name=TEST_AGENT_NAME,
        definition=PromptAgentDefinition(
            model=MODEL_DEPLOYMENT,
            instructions=INSTRUCTIONS,
            tools=FOUNDRY_TOOLS
        )
    )

    print("\nTEST AGENT CREATED")
    print("Name:", agent.name)
    print("Version:", agent.version)

    print("\nRegistered tool definitions:")

    for tool in FOUNDRY_TOOLS:
        print("-", tool.name)
# ==========================================
# LRI FOUNDRY TOOL REGISTRY
# Contract-driven tool definitions
# ==========================================

import json
from pathlib import Path

from azure.ai.projects.models import FunctionTool


BASE_DIR = Path(__file__).resolve().parent

CONTRACT_FILE = (
    BASE_DIR
    / "reference"
    / "Tool_Contracts.json"
)


# ==========================================
# TOOLS EXPOSED TO FOUNDRY
# ==========================================

REGISTERED_TOOL_NAMES = [
    "get_employee_context",
    "search_knowledge_base",
    "find_similar_tickets",
    "get_active_incidents",
    "submit_for_approval",
    "log_agent_action"
]


# ==========================================
# LOAD OFFICIAL CONTRACTS
# ==========================================

def load_tool_contracts():

    with CONTRACT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        contracts = json.load(file)

    return {
        tool["name"]: tool
        for tool in contracts["tools"]
    }


# ==========================================
# BUILD FOUNDRY TOOL DEFINITIONS
# ==========================================

def create_foundry_tools():

    contracts = load_tool_contracts()

    tools = []

    for name in REGISTERED_TOOL_NAMES:

        if name not in contracts:
            raise ValueError(
                f"Missing tool contract: {name}"
            )

        contract = contracts[name]

        parameters = dict(contract["input"])

        # Prevent unexpected model arguments
        parameters["additionalProperties"] = False

        tool = FunctionTool(
            name=name,
            description=contract["description"],
            parameters=parameters,
            strict=False
        )

        tools.append(tool)

    return tools


FOUNDRY_TOOLS = create_foundry_tools()
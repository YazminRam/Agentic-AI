from foundry_tool_registry import (
    FOUNDRY_TOOLS,
    REGISTERED_TOOL_NAMES,
    load_tool_contracts
)


def test_six_tools_registered():

    assert len(FOUNDRY_TOOLS) == 6


def test_unique_tool_names():

    names = [
        tool.name
        for tool in FOUNDRY_TOOLS
    ]

    assert len(names) == len(set(names))


def test_required_tools_present():

    names = {
        tool.name
        for tool in FOUNDRY_TOOLS
    }

    assert "log_agent_action" in names

    assert "submit_for_approval" in names


def test_registered_names_match_contracts():

    contracts = load_tool_contracts()

    for name in REGISTERED_TOOL_NAMES:

        assert name in contracts


def test_registry_parameters_match_contracts():

    contracts = load_tool_contracts()

    for tool in FOUNDRY_TOOLS:

        expected = contracts[tool.name]["input"]

        actual = tool.parameters

        assert actual["properties"] == expected["properties"]

        assert actual["required"] == expected["required"]


def test_incident_tool_uses_official_name():

    names = {
        tool.name
        for tool in FOUNDRY_TOOLS
    }

    assert "get_active_incidents" in names

    assert "find_related_incidents" not in names
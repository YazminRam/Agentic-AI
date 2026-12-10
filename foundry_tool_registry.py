# ==========================================
# LRI FOUNDRY TOOL REGISTRY
# ==========================================

from azure.ai.projects.models import FunctionTool


def create_tool(name, description, properties, required):

    return FunctionTool(
        name=name,
        description=description,
        parameters={
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False
        },
        strict=False
    )


# ==========================================
# 1. EMPLOYEE LOOKUP
# ==========================================

employee_tool = create_tool(
    name="get_employee_context",
    description="Retrieve employee information by employee ID.",
    properties={
        "requester_id": {
            "type": "string"
        }
    },
    required=["requester_id"]
)


# ==========================================
# 2. HUMAN APPROVAL
# ==========================================

approval_tool = create_tool(
    name="submit_for_approval",
    description=(
        "Create a pending human approval request. "
        "Never execute the proposed action."
    ),
    properties={
        "ticket_id": {
            "type": "string"
        },
        "proposed_action": {
            "type": "object"
        },
        "reason": {
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    },
    required=[
        "ticket_id",
        "proposed_action",
        "reason"
    ]
)


# ==========================================
# 3. AUDIT LOGGING
# ==========================================

audit_tool = create_tool(
    name="log_agent_action",
    description="Record an auditable helpdesk workflow event.",
    properties={
        "run_id": {
            "type": "string"
        },
        "ticket_id": {
            "type": "string"
        },
        "step": {
            "type": "string",
            "enum": [
                "intake",
                "context",
                "triage",
                "policy",
                "action",
                "review"
            ]
        },
        "result": {
            "type": "object"
        },
        "confidence": {
            "type": ["number", "null"]
        }
    },
    required=[
        "run_id",
        "ticket_id",
        "step",
        "result"
    ]
)


# ==========================================
# 4. KNOWLEDGE BASE SEARCH
# ==========================================

knowledge_tool = create_tool(
    name="search_knowledge_base",
    description=(
        "Search LRI knowledge articles. "
        "Restricted or outdated troubleshooting "
        "steps must not be exposed."
    ),
    properties={
        "service_id": {
            "type": "string"
        },
        "query": {
            "type": "string"
        },
        "limit": {
            "type": "integer",
            "minimum": 1,
            "maximum": 5
        }
    },
    required=["service_id", "query"]
)


# ==========================================
# 5. SIMILAR TICKET SEARCH
# ==========================================

similar_ticket_tool = create_tool(
    name="find_similar_tickets",
    description="Find similar historical helpdesk tickets.",
    properties={
        "ticket": {
            "type": "object"
        },
        "service_id": {
            "type": "string"
        },
        "limit": {
            "type": "integer",
            "minimum": 1,
            "maximum": 5
        }
    },
    required=["ticket", "service_id"]
)


# ==========================================
# 6. INCIDENT CORRELATION
# ==========================================

incident_tool = create_tool(
    name="find_related_incidents",
    description=(
        "Find candidate incidents using ticket, "
        "employee, service, location, and symptoms. "
        "Results are not confirmed incident links."
    ),
    properties={
        "ticket": {
            "type": "object"
        },
        "employee": {
            "type": "object"
        },
        "service_id": {
            "type": "string"
        }
    },
    required=[
        "ticket",
        "employee",
        "service_id"
    ]
)


# ==========================================
# REGISTERED TOOL COLLECTION
# ==========================================

FOUNDRY_TOOLS = [
    employee_tool,
    approval_tool,
    audit_tool,
    knowledge_tool,
    similar_ticket_tool,
    incident_tool
]
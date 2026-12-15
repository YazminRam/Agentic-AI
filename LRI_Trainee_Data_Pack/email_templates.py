EMAIL_TEMPLATES = {

    "ticket_received": """
Hello {requester_id},

Your incident has been received and is currently
being reviewed by our support team.

Incident Number: {ticket_number}
Priority: {priority}

We will provide additional updates as your
incident progresses.

Thank you,
IT Support Team
""",

    "ticket_assigned": """
Hello {requester_id},

Your incident has been reviewed and assigned
to the appropriate support team.

Incident Number: {ticket_id}
Assigned Team: {default_resolver_group_id}

The assigned team will review your request
and provide further assistance.

Thank you,
IT Support Team
""",

    "missing_information": """
Hello {requester_id},

We are reviewing your incident and need
additional information before proceeding.

Incident Number: {ticket_id}

Information Required:
{missing_information}

Please reply with the requested details
so we can continue troubleshooting.

Thank you,
IT Support Team
""",

"assignment_group": """
Hello {default_resolver_group_id} Team,

The Triage Agent has assigned the following
incident to your group for review and resolution.

Incident Number: {ticket_number}
Short Description: {short_description}
Priority: {priority}
Category: {category}
Assignment Group: {assignment_group}

ACTION REQUIRED:

Please review the incident, validate the
assignment, and begin the appropriate
investigation and resolution activities.

If the incident has been assigned incorrectly,
please follow the established reassignment
procedure.

Thank you,
IT Support Triage Agent
""",

"mandatory_review": """
Hello Incident Ticket Supervisor,

The AI Triage Agent has identified an incident
requiring mandatory supervisory review.

INCIDENT DETAILS

Incident Number: {ticket_id}
Priority: {priority}
Category: {category}
Subcategory: {subcategory}
Service: {service_id}
Proposed Assignment Group: {default_resolver_group_id}

Reason for Review: {review_reasons}
AI Confidence Score: {confidence}
Approval Reference: {approval_id}

ACTION REQUIRED

As the Incident Ticket Supervisor, please
review the incident and take action.

The incident will remain pending mandatory
review until an authorized decision is recorded.

Thank you,
IT Support Triage Agent
"""

}
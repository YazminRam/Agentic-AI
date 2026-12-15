const API_BASE_URL = "http://127.0.0.1:8000/api";

function buildTicketHistory(ticket) {
  const history = [
    {
      time: ticket.created_utc,
      actor: "Requester",
      text: `Ticket raised through ${ticket.channel}`,
    },
  ];

  if (ticket.triage_result) {
    history.push({
      time: ticket.created_utc,
      actor: "Agent",
      text: "Agent triage results available",
    });
  }

  return history;
}

function mapBackendTicket(ticket) {
  const result = ticket.triage_result || {};

  let status = "progress";

  if (result.mandatory_review === true) {
    status = "pending";
  } else if (
    ticket.triage_status === "processed" ||
    (ticket.triage_result && result.mandatory_review === false)
  ) {
    status = "processed";
  }

  const group = result.resolver_group_id || "Not assigned";

  return {
    id: ticket.ticket_id,
    created: ticket.created_utc,
    subject: ticket.subject,
    description: ticket.description,
    requester: `Employee ${ticket.requester_id}`,
    requesterTitle: "Not available",
    site: ticket.site,
    channel: ticket.channel,
    reportedPriority: ticket.reported_priority,
    priority: result.priority || ticket.reported_priority,
    category: result.category || "Not classified",
    service: result.service_id || "Not identified",
    group,
    groupName: group,
    confidence:
      typeof result.confidence === "number"
        ? Math.round(result.confidence * 100)
        : null,
    reviewReasons: result.review_reasons || [],
    attachment: ticket.attachments_note || null,
    status,
    history: buildTicketHistory(ticket),
  };
}

export async function getTickets() {
  const response = await fetch(`${API_BASE_URL}/tickets`);

  if (!response.ok) {
    throw new Error(
      `Unable to load tickets. Server returned ${response.status}.`,
    );
  }

  const data = await response.json();

  return data.tickets.map(mapBackendTicket);
}

/** Local-only review placeholder. Not saved to the Python backend. */
export function reviewTicket(ticket, decision, note, reviewer) {
  const approved = decision === "approve";
  const text = approved
    ? `Approved and routed to ${ticket.group}`
    : "Returned to the agent for another look";

  return {
    ...ticket,
    status: approved ? "processed" : "progress",
    history: [
      ...ticket.history,
      {
        time: new Date().toISOString(),
        actor: reviewer,
        text,
        note: note.trim() || null,
      },
    ],
  };
}

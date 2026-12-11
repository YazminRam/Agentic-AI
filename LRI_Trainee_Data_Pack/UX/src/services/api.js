// Mock data layer. When the backend is ready, replace the bodies of these
// functions with real requests; the components only depend on their return values.
import mockTickets from '../data/mockTickets.json';

const addMinutes = (iso, minutes) =>
  new Date(new Date(iso).getTime() + minutes * 60000).toISOString();

function buildHistory(t) {
  const history = [
    { time: t.created, actor: 'Requester', text: `Ticket raised by ${t.channel}` },
    { time: addMinutes(t.created, 1), actor: 'Agent', text: `Started triage: ${t.category}` },
  ];
  if (t.status === 'progress') return history;

  if (t.reviewReasons.length === 0) {
    history.push({ time: addMinutes(t.created, 3), actor: 'Agent', text: `Ticket processed and routed to ${t.group}` });
    return history;
  }
  history.push({ time: addMinutes(t.created, 3), actor: 'Agent', text: 'Submitted for human approval' });
  if (t.status === 'processed') {
    history.push({ time: addMinutes(t.created, 5), actor: 'Reviewer', text: `Approved and routed to ${t.group}` });
  }
  return history;
}

export function getTickets() {
  return mockTickets.map((t) => ({ ...t, history: buildHistory(t) }));
}

/** Returns the updated ticket. decision: 'approve' | 'return' */
export function reviewTicket(ticket, decision, note, reviewer) {
  const approved = decision === 'approve';
  const text = approved
    ? `Approved and routed to ${ticket.group}`
    : 'Returned to the agent for another look';
  return {
    ...ticket,
    status: approved ? 'processed' : 'progress',
    history: [
      ...ticket.history,
      { time: new Date().toISOString(), actor: reviewer, text, note: note.trim() || null },
    ],
  };
}

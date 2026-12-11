export const STATUS = {
  processed: { label: 'Processed', badge: 'Routed' },
  pending: { label: 'Pending Approval', badge: 'Awaiting Approval' },
  progress: { label: 'In Progress', badge: 'In Progress' },
};

const formatter = new Intl.DateTimeFormat('en-US', {
  month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'UTC',
});
export const formatTime = (iso) => formatter.format(new Date(iso));

export const lastEvent = (ticket) => ticket.history[ticket.history.length - 1];

export function activityText(ticket) {
  if (ticket.status === 'pending') return `Pending approval – ${ticket.subject}`;
  if (ticket.status === 'progress') return `Agent working on – ${ticket.subject}`;
  return lastEvent(ticket).actor === 'Agent'
    ? `Ticket processed and routed to ${ticket.group}`
    : `Approved and routed to ${ticket.group}`;
}

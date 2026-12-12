import Icon from "./Icon.jsx";
import { PriorityBadge, StatusBadge } from "./Badges.jsx";
import { STATUS, formatTime } from "../ticketStatus.js";

/** rows: [{ key, time, text, ticket }] for all matching tickets. */
export default function TicketTable({
  rows,
  view,
  onView,
  pendingCount,
  statusFilter,
  onClearStatus,
  query,
  onQuery,
  resultCount,
  onOpenTicket,
}) {
  const tabs = [
    ["all", "All Activity"],
    ["approvals", `Approvals (${pendingCount})`],
    ["agent", "Agent Activity"],
  ];

  return (
    <section className="panel activity-panel" aria-labelledby="activity-title">
      <div className="panel-head">
        <span className="head-clock">
          <Icon name="clock" size={36} />
        </span>
        <h2 id="activity-title">Recent Activity &amp; Approvals</h2>
        <div className="tabs" role="group" aria-label="Activity view">
          {tabs.map(([key, label]) => (
            <button
              type="button"
              key={key}
              className="tab"
              aria-pressed={view === key}
              onClick={() => onView(key)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      <div className="table-tools">
        <label className="search">
          <Icon name="search" size={18} />
          <input
            type="search"
            value={query}
            onChange={(e) => onQuery(e.target.value)}
            placeholder="Search tickets"
            aria-label="Search tickets"
          />
        </label>

        {statusFilter && (
          <button
            type="button"
            className="filter-chip"
            onClick={onClearStatus}
            aria-label={`Clear ${STATUS[statusFilter].label} filter`}
          >
            {STATUS[statusFilter].label}
            <Icon name="close" size={14} strokeWidth={2.5} />
          </button>
        )}
      </div>

      <div className="activity-table-wrap">
        <table className="activity">
          <thead>
            <tr>
              <th>Time (UTC)</th>
              <th>Ticket ID</th>
              <th>Activity / Approval</th>
              <th>Priority</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {rows.map(({ key, time, text, ticket }) => (
              <tr key={key} onClick={() => onOpenTicket(ticket.id)}>
                <td className="c-time">{formatTime(time)}</td>
                <td className="c-id">
                  <button
                    type="button"
                    aria-label={`Open ${ticket.id}, ${ticket.subject}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      onOpenTicket(ticket.id);
                    }}
                  >
                    {ticket.id}
                  </button>
                </td>
                <td className="c-text">{text}</td>
                <td className="c-priority">
                  <PriorityBadge value={ticket.priority} />
                </td>
                <td className="c-status">
                  <StatusBadge status={ticket.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {rows.length === 0 && (
          <p className="empty">
            {query
              ? `No tickets match “${query}”.`
              : "Nothing is waiting here right now."}
          </p>
        )}
      </div>

      <div className="table-footer">
        <span aria-live="polite">
          {resultCount} {resultCount === 1 ? "result" : "results"}
        </span>
      </div>
    </section>
  );
}

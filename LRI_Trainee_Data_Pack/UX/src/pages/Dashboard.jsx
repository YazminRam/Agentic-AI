import React, { useState } from "react";
import {
  Ticket,
  CheckCircle2,
  Users,
  Zap,
  Activity,
  Clock,
  ShieldCheck,
  ArrowUpRight,
  ArrowDownRight,
  Search,
  Filter,
  MoreHorizontal,
} from "lucide-react";
import "./Dashboard.css";

const ticketData = [
  {
    time: "Nov 30, 15:24",
    id: "TKT-1007",
    activity: "Ticket processed and routed to RG-NET",
    priority: "P3",
    status: "Routed",
  },
  {
    time: "Nov 30, 12:37",
    id: "TKT-1049",
    activity: "Payroll access request",
    priority: "P2",
    status: "Awaiting Approval",
  },
  {
    time: "Nov 30, 11:09",
    id: "TKT-1023",
    activity: "LedgerOne posting is slow",
    priority: "P2",
    status: "Awaiting Approval",
  },
  {
    time: "Nov 30, 10:22",
    id: "TKT-1014",
    activity: "Suspicious email received",
    priority: "P2",
    status: "Awaiting Approval",
  },
  {
    time: "Nov 29, 16:45",
    id: "TKT-1002",
    activity: "Network connectivity issue resolved",
    priority: "P3",
    status: "Completed",
  },
];

function StatCard({ icon: Icon, title, value, change, color, direction }) {
  return (
    <div className="dash-stat-card">
      <div className={`dash-stat-icon ${color}`}>
        <Icon size={25} strokeWidth={2} />
      </div>

      <div className="dash-stat-info">
        <span className="dash-stat-title">{title}</span>
        <div className="dash-stat-bottom">
          <h2>{value}</h2>
          {change && (
            <span className={`dash-stat-change ${direction}`}>
              {direction === "up" ? (
                <ArrowUpRight size={13} />
              ) : (
                <ArrowDownRight size={13} />
              )}
              {change}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

function TicketChart() {
  const chartData = [
    { label: "Auto-Routed", value: 34, color: "#61C2F9", percent: "57%" },
    { label: "Pending Approval", value: 8, color: "#C2A0F5", percent: "13%" },
    { label: "In Progress", value: 12, color: "#21388D", percent: "20%" },
    { label: "Completed", value: 6, color: "#A5A3F5", percent: "10%" },
  ];

  return (
    <section className="dash-panel chart-panel">
      <div className="dash-panel-heading">
        <div>
          <h3>
            <Activity size={19} />
            Ticket Status
          </h3>
          <p>Overview of all submitted tickets</p>
        </div>
        <button className="dash-icon-button" aria-label="More options">
          <MoreHorizontal size={20} />
        </button>
      </div>

      <div className="chart-content">
        <div className="donut-chart">
          <div className="donut-inner">
            <strong>60</strong>
            <span>Total Tickets</span>
          </div>
        </div>

        <div className="chart-legend">
          {chartData.map((item) => (
            <div className="chart-legend-item" key={item.label}>
              <span className="legend-dot" style={{ background: item.color }} />
              <span className="legend-label">{item.label}</span>
              <strong>{item.value}</strong>
              <small>{item.percent}</small>
            </div>
          ))}
        </div>
      </div>

      <div className="chart-footer">
        <span>
          <i /> Ticket distribution
        </span>
        <span>Updated recently</span>
      </div>
    </section>
  );
}

function ActivityTable() {
  const [filter, setFilter] = useState("All Activity");
  const [search, setSearch] = useState("");

  const filteredTickets = ticketData.filter((ticket) => {
    const matchesFilter =
      filter === "All Activity" ||
      (filter === "Approvals" && ticket.status === "Awaiting Approval") ||
      (filter === "Agent Activity" && ticket.status !== "Awaiting Approval");

    const matchesSearch =
      ticket.id.toLowerCase().includes(search.toLowerCase()) ||
      ticket.activity.toLowerCase().includes(search.toLowerCase());

    return matchesFilter && matchesSearch;
  });

  return (
    <section className="dash-panel activity-panel">
      <div className="dash-panel-heading activity-heading">
        <div>
          <h3>
            <Clock size={19} />
            Recent Activity & Approvals
          </h3>
          <p>Monitor the latest ticket activity</p>
        </div>

        <button className="dash-outline-button">
          <Filter size={14} /> Filter
        </button>
      </div>

      <div className="activity-toolbar">
        <div className="activity-tabs">
          {["All Activity", "Approvals", "Agent Activity"].map((item) => (
            <button
              key={item}
              className={filter === item ? "active" : ""}
              onClick={() => setFilter(item)}
            >
              {item}
              {item === "Approvals" && <span className="tab-count">8</span>}
            </button>
          ))}
        </div>

        <div className="activity-search">
          <Search size={15} />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search tickets..."
          />
        </div>
      </div>

      <div className="activity-table-wrap">
        <table className="activity-table">
          <thead>
            <tr>
              <th>TIME (UTC)</th>
              <th>TICKET ID</th>
              <th>ACTIVITY / APPROVAL</th>
              <th>PRIORITY</th>
              <th>STATUS</th>
            </tr>
          </thead>

          <tbody>
            {filteredTickets.map((ticket) => (
              <tr key={ticket.id}>
                <td className="ticket-time">{ticket.time}</td>
                <td className="ticket-id">{ticket.id}</td>
                <td className="ticket-description">{ticket.activity}</td>
                <td>
                  <span
                    className={`priority-badge ${ticket.priority.toLowerCase()}`}
                  >
                    {ticket.priority}
                  </span>
                </td>
                <td>
                  <span
                    className={`ticket-status ${
                      ticket.status === "Routed"
                        ? "status-routed"
                        : ticket.status === "Completed"
                          ? "status-completed"
                          : "status-pending"
                    }`}
                  >
                    {ticket.status}
                  </span>
                </td>
              </tr>
            ))}

            {filteredTickets.length === 0 && (
              <tr>
                <td colSpan="5" className="empty-table">
                  No matching tickets found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="table-footer">
        <span>
          Showing {filteredTickets.length} of {ticketData.length} activities
        </span>
        <button
          onClick={() => {
            setFilter("All Activity");
            setSearch("");
          }}
        >
          Reset filters
        </button>
      </div>
    </section>
  );
}

export default function Dashboard() {
  return (
    <main className="dashboard-container">
      <div className="dashboard-welcome">
        <div>
          <span className="welcome-label">OVERVIEW</span>
          <h1>Dashboard</h1>
          <p>Welcome back! Here's what's happening with your IT helpdesk.</p>
        </div>

        <div className="dashboard-date">
          <Clock size={15} />
          Live dashboard
          <span className="live-dot" />
        </div>
      </div>

      <div className="dashboard-stats">
        <StatCard
          icon={Ticket}
          title="Total Tickets"
          value="60"
          change="12%"
          direction="up"
          color="stat-blue"
        />
        <StatCard
          icon={CheckCircle2}
          title="Processed"
          value="42"
          change="8%"
          direction="up"
          color="stat-green"
        />
        <StatCard
          icon={Users}
          title="Pending Approval"
          value="8"
          change="2"
          direction="down"
          color="stat-purple"
        />
        <StatCard
          icon={Zap}
          title="Auto-Routed"
          value="34"
          change="81%"
          direction="up"
          color="stat-yellow"
        />
      </div>

      <div className="dashboard-main-grid">
        <TicketChart />
        <ActivityTable />
      </div>

      <div className="dashboard-bottom">
        <div className="agent-health">
          <div className="health-icon">
            <ShieldCheck size={19} />
          </div>
          <div>
            <strong>AI Agent Operational</strong>
            <span>All systems functioning normally</span>
          </div>
          <span className="health-indicator">Online</span>
        </div>

        <span className="dashboard-updated">Last updated: Just now</span>
      </div>
    </main>
  );
}

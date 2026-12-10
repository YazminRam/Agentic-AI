
import React, { useState } from "react";
import {
  LayoutDashboard,
  Ticket,
  Bell,
  CheckCircle2,
  Users,
  Zap,
  Clock,
  Activity,
  ShieldCheck,
  ArrowUpRight,
  Search,
  Filter,
  ChevronDown,
  MoreHorizontal,
} from "lucide-react";

import "./App.css";

const initialTickets = [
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

function Header({ page, navigate }) {
  return (
    <header className="header">
      <div className="brand">
        <div className="brand-icon">▲</div>
        <div>
          <strong>Lydian Ridge</strong>
          <br />
          Industries
        </div>
      </div>

      <div className="header-divider" />

      <div className="header-title">
        <h2>LRI SmartDesk AI</h2>
        <span>IT Helpdesk Triage Agent (Agent Manager)</span>
      </div>

      <nav className="header-nav">
        <button
          className={page === "dashboard" ? "nav-active" : ""}
          onClick={() => navigate("dashboard")}
        >
          <LayoutDashboard size={16} />
          Dashboard
        </button>

        <button
          className={page === "submit" ? "nav-active" : ""}
          onClick={() => navigate("submit")}
        >
          <Ticket size={16} />
          Submit Ticket
        </button>
      </nav>

      <button className="notification" aria-label="Notifications">
        <Bell size={20} />
        <i />
      </button>

      <div className="profile">
        <div className="avatar">BM</div>
        <span>Bernal Moreno, V.</span>
        <ChevronDown size={15} />
      </div>
    </header>
  );
}

function StatCard({ icon: Icon, title, value, change, color }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={27} />
      </div>

      <div className="stat-info">
        <span>{title}</span>

        <div className="stat-value-row">
          <h2>{value}</h2>

          {change && (
            <small>
              <ArrowUpRight size={13} />
              {change}
            </small>
          )}
        </div>
      </div>
    </div>
  );
}

function TicketChart() {
  const legend = [
    { label: "Auto-Routed", value: 34, percent: "57%", color: "#61C2F9" },
    { label: "Pending Approval", value: 8, percent: "13%", color: "#C2A0F5" },
    { label: "In Progress", value: 12, percent: "20%", color: "#21388D" },
    { label: "Completed", value: 6, percent: "10%", color: "#A5A3F5" },
  ];

  return (
    <section className="panel chart-panel">
      <div className="panel-heading">
        <div>
          <h3>
            <Activity size={19} />
            Ticket Status
          </h3>
          <p>Overview of submitted tickets</p>
        </div>

        <button className="icon-button" aria-label="More chart options">
          <MoreHorizontal size={20} />
        </button>
      </div>

      <div className="chart-content">
        <div className="donut">
          <div className="donut-center">
            <strong>60</strong>
            <span>Total Tickets</span>
          </div>
        </div>

        <div className="chart-legend">
          {legend.map((item) => (
            <div className="legend-item" key={item.label}>
              <i style={{ background: item.color }} />
              <span>{item.label}</span>
              <strong>{item.value}</strong>
              <small>{item.percent}</small>
            </div>
          ))}
        </div>
      </div>

      <div className="chart-footer">
        <span>Ticket distribution</span>
        <span>All time</span>
      </div>
    </section>
  );
}

function ActivityTable({ tickets }) {
  const [filter, setFilter] = useState("All Activity");
  const [search, setSearch] = useState("");

  const filteredTickets = tickets.filter((ticket) => {
    const matchesFilter =
      filter === "All Activity" ||
      (filter === "Approvals" &&
        ticket.status === "Awaiting Approval") ||
      (filter === "Agent Activity" &&
        ticket.status !== "Awaiting Approval");

    const matchesSearch =
      ticket.id.toLowerCase().includes(search.toLowerCase()) ||
      ticket.activity.toLowerCase().includes(search.toLowerCase());

    return matchesFilter && matchesSearch;
  });

  return (
    <section className="panel activity-panel">
      <div className="panel-heading">
        <div>
          <h3>
            <Clock size={19} />
            Recent Activity & Approvals
          </h3>
          <p>Monitor your latest ticket activity</p>
        </div>

        <button className="filter-button">
          <Filter size={14} />
          Filter
        </button>
      </div>

      <div className="activity-toolbar">
        <div className="filter-tabs">
          {["All Activity", "Approvals", "Agent Activity"].map((item) => (
            <button
              key={item}
              className={filter === item ? "selected" : ""}
              onClick={() => setFilter(item)}
            >
              {item}
              {item === "Approvals" && (
                <span className="tab-count">8</span>
              )}
            </button>
          ))}
        </div>

        <div className="search-box">
          <Search size={15} />
          <input
            placeholder="Search tickets..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="table-wrap">
        <table>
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
                <td className="time-cell">{ticket.time}</td>
                <td className="id-cell">{ticket.id}</td>
                <td>{ticket.activity}</td>
                <td>
                  <span className={`priority ${ticket.priority.toLowerCase()}`}>
                    {ticket.priority}
                  </span>
                </td>
                <td>
                  <span
                    className={`status ${
                      ticket.status === "Routed"
                        ? "routed"
                        : ticket.status === "Completed"
                          ? "completed"
                          : "pending"
                    }`}
                  >
                    {ticket.status}
                  </span>
                </td>
              </tr>
            ))}

            {filteredTickets.length === 0 && (
              <tr>
                <td colSpan="5" className="empty-cell">
                  No tickets found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="table-footer">
        <span>Showing {filteredTickets.length} activities</span>

        <button
          onClick={() => {
            setFilter("All Activity");
            setSearch("");
          }}
        >
          Clear filters
        </button>
      </div>
    </section>
  );
}

function Dashboard() {
  const [tickets] = useState(initialTickets);

  return (
    <main className="dashboard-page">
      <div className="welcome-section">
        <div>
          <span className="eyebrow">OVERVIEW</span>
          <h1>Dashboard</h1>
          <p>
            Welcome back! Here's what's happening with your IT helpdesk.
          </p>
        </div>

        <div className="live-status">
          <span className="live-dot" />
          Live Dashboard
        </div>
      </div>

      <div className="stats-grid">
        <StatCard
          icon={Ticket}
          title="Total Tickets"
          value="60"
          change="12%"
          color="purple"
        />

        <StatCard
          icon={CheckCircle2}
          title="Processed"
          value="42"
          change="8%"
          color="green"
        />

        <StatCard
          icon={Users}
          title="Pending Approval"
          value="8"
          color="blue"
        />

        <StatCard
          icon={Zap}
          title="Auto-Routed"
          value="34"
          change="81%"
          color="yellow"
        />
      </div>

      <div className="dashboard-grid">
        <TicketChart />
        <ActivityTable tickets={tickets} />
      </div>

      <footer className="dashboard-footer">
        <div className="agent-health">
          <ShieldCheck size={19} />
          <div>
            <strong>AI Agent Operational</strong>
            <span>System status indicator</span>
          </div>
          <span className="online-badge">Online</span>
        </div>

        <span className="updated-time">
          Last updated: Just now
        </span>
      </footer>
    </main>
  );
}

export default function App() {
  const [page, setPage] = useState("dashboard");

  return (
    <div className="app">
      <Header page={page} navigate={setPage} />

      {page === "dashboard" ? (
        <Dashboard />
      ) : (
        <main className="dashboard-page">
          <h1>Submit Ticket</h1>
          <p>Your ticket submission page will be added next.</p>
          <button
            className="back-button"
            onClick={() => setPage("dashboard")}
          >
            Back to Dashboard
          </button>
        </main>
      )}
    </div>
  );
}

  return (
    <div className="app">
      <Header page={page} navigate={setPage} />
      {page === "dashboard" ? (
        <Dashboard tickets={tickets} />
      ) : (
        <SubmitTicket onSubmit={addTicket} />
      )}
    </div>
  );


import Dashboard from "./pages/Dashboard";

import React, { useState } from "react";
import {
  LayoutDashboard,
  Ticket,
  Bell,
  CheckCircle2,
  Users,
  Zap,
  Clock,
  Paperclip,
  Send,
  ChevronDown,
  Network,
  CircleHelp,
  Menu,
  X,
  Bot,
  Activity,
  ShieldCheck,
} from "lucide-react";
import "./App.css";

import SubmitTicket from "./pages/SubmitTicket.jsx";

function App() {
  return (
    <SubmitTicket />
  );
}
export default App;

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
    activity: "Pending approval – Payroll access request",
    priority: "P2",
    status: "Awaiting Approval",
  },
  {
    time: "Nov 30, 11:09",
    id: "TKT-1023",
    activity: "Pending approval – LedgerOne posting is slow",
    priority: "P2",
    status: "Awaiting Approval",
  },
  {
    time: "Nov 30, 10:22",
    id: "TKT-1014",
    activity: "Pending approval – Suspicious email received",
    priority: "P2",
    status: "Awaiting Approval",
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
          <LayoutDashboard size={16} /> Dashboard
        </button>
        <button
          className={page === "submit" ? "nav-active" : ""}
          onClick={() => navigate("submit")}
        >
          <Ticket size={16} /> Submit Ticket
        </button>
      </nav>

      <button className="notification">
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

function StatCard({ icon: Icon, label, value, color, sub }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={32} />
      </div>
      <div>
        <span>{label}</span>
        <h2>
          {value} <small>{sub}</small>
        </h2>
      </div>
    </div>
  );
}

function Dashboard({ tickets }) {
  const [filter, setFilter] = useState("All Activity");

  const filteredTickets = tickets.filter((t) => {
    if (filter === "Approvals") return t.status === "Awaiting Approval";
    if (filter === "Agent Activity") return t.status !== "Awaiting Approval";
    return true;
  });

  return (
    <main className="dashboard-page">
      <div className="stats-grid">
        <StatCard
          icon={Ticket}
          label="Total Tickets"
          value={60}
          color="purple"
        />
        <StatCard
          icon={CheckCircle2}
          label="Processed"
          value={42}
          color="green"
        />
        <StatCard
          icon={Users}
          label="Pending Approval"
          value={8}
          color="blue"
        />
        <StatCard
          icon={Zap}
          label="Auto-Routed"
          value={34}
          sub="(81%)"
          color="yellow"
        />
      </div>

      <div className="dashboard-grid">
        <section className="panel status-panel">
          <h3>
            <Activity size={21} /> Ticket Status
          </h3>
          <div className="status-content">
            <div className="donut">
              <div className="donut-center">
                <strong>60</strong>
                <span>Tickets</span>
              </div>
            </div>
            <div className="legend">
              {[
                ["Auto-Routed", "34 (57%)", "teal"],
                ["Pending Approval", "8 (13%)", "yellow"],
                ["In Progress", "12 (20%)", "purple"],
                ["Completed", "6 (10%)", "blue"],
              ].map(([name, value, color]) => (
                <div className="legend-item" key={name}>
                  <i className={color} />
                  <span>{name}</span>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="panel activity-panel">
          <div className="panel-heading">
            <h3>
              <Clock size={21} /> Recent Activity & Approvals
            </h3>
            <div className="filter-tabs">
              {["All Activity", "Approvals", "Agent Activity"].map((f) => (
                <button
                  key={f}
                  className={filter === f ? "selected" : ""}
                  onClick={() => setFilter(f)}
                >
                  {f}
                  {f === "Approvals" ? " (8)" : ""}
                </button>
              ))}
            </div>
          </div>

          <div className="table-wrap">
            <table>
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
                {filteredTickets.map((ticket) => (
                  <tr key={ticket.id}>
                    <td>{ticket.time}</td>
                    <td>{ticket.id}</td>
                    <td>{ticket.activity}</td>
                    <td>
                      <span className="priority">{ticket.priority}</span>
                    </td>
                    <td>
                      <span
                        className={`status ${ticket.status === "Routed" ? "routed" : "pending"}`}
                      >
                        {ticket.status}
                      </span>
                    </td>
                  </tr>
                ))}
                {filteredTickets.length === 0 && (
                  <tr>
                    <td colSpan="5">No activity found.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <div className="dashboard-footer">
        <div>
          <ShieldCheck size={17} /> AI Agent Operational
        </div>
        <span>Last updated: Just now</span>
      </div>
    </main>
  );
}

function SubmitTicket({ onSubmit }) {
  const [form, setForm] = useState({
    subject: "",
    service: "VPN – Remote Access",
    category: "Network",
    priority: "P3 – Standard (I can work with a workaround)",
    details: "",
  });

  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");

  const update = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!form.subject.trim()) {
      setMessage("Please enter a ticket subject.");
      return;
    }

    const ticket = {
      ...form,
      id: `TKT-${1000 + Math.floor(Math.random() * 9000)}`,
      time: new Date().toLocaleString(),
      activity: form.subject,
      status: "Routed",
    };

    onSubmit(ticket);
    setMessage("Your ticket has been successfully submitted!");
    setForm({
      subject: "",
      service: "VPN – Remote Access",
      category: "Network",
      priority: "P3 – Standard (I can work with a workaround)",
      details: "",
    });
    setFile(null);
  };

  return (
    <main className="submit-page">
      <div className="submit-brand">
        <div className="brand-icon">▲</div>
        <strong>
          Lydian Ridge
          <br />
          Industries
        </strong>
      </div>

      <section className="submit-heading">
        <h1>Submit an IT Support Ticket</h1>
        <p>
          Tell us what you need help with, and our AI agent will triage your
          request.
        </p>
      </section>

      <div className="submit-layout">
        <form className="ticket-form" onSubmit={handleSubmit}>
          <label>
            What do you need help with? <b>*</b>
          </label>
          <input
            name="subject"
            value={form.subject}
            onChange={update}
            placeholder="e.g. My VPN keeps disconnecting"
            required
          />

          <div className="form-row">
            <div>
              <label>
                Related Service <b>*</b>
              </label>
              <select name="service" value={form.service} onChange={update}>
                <option>VPN – Remote Access</option>
                <option>Email & Outlook</option>
                <option>Hardware & Devices</option>
                <option>Payroll System</option>
                <option>Network & Connectivity</option>
                <option>Software & Applications</option>
              </select>
            </div>

            <div>
              <label>Category (optional)</label>
              <select name="category" value={form.category} onChange={update}>
                <option>Network</option>
                <option>Hardware</option>
                <option>Software</option>
                <option>Security</option>
                <option>Access Management</option>
                <option>Other</option>
              </select>
            </div>
          </div>

          <label>
            Priority (optional) <CircleHelp size={13} />
          </label>
          <select name="priority" value={form.priority} onChange={update}>
            <option>P1 – Critical (Business operations stopped)</option>
            <option>P2 – High (Major impact)</option>
            <option>P3 – Standard (I can work with a workaround)</option>
            <option>P4 – Low (General request)</option>
          </select>

          <div className="details-label">
            <label>Additional details</label>
            <span>{form.details.length} / 500</span>
          </div>

          <textarea
            name="details"
            maxLength={500}
            value={form.details}
            onChange={update}
            placeholder="Add more context (what you were doing, error messages, affected sites, etc.)"
          />

          <div className="form-bottom">
            <label className="file-upload">
              <Paperclip size={19} />
              <span>
                <strong>Attach a file (optional)</strong>
                <small>Screenshots, error logs, etc. (max 10 MB)</small>
                {file && <small>{file.name}</small>}
              </span>
              <input type="file" onChange={(e) => setFile(e.target.files[0])} />
            </label>

            <button className="submit-button" type="submit">
              <Send size={16} /> Submit Ticket
            </button>
          </div>

          {message && <div className="form-message">{message}</div>}
        </form>

        <div className="ai-assistant">
          <div className="assistant-orbit">
            <div className="assistant-face">
              <div className="eyes">
                <i />
                <i />
              </div>
              <div className="mouth" />
            </div>
            <div className="assistant-body">
              <div className="assistant-core" />
            </div>
            <div className="assistant-laptop">
              <div />
            </div>
          </div>
          <div className="assistant-caption">
            <Bot size={17} /> Your AI Helpdesk Assistant
          </div>
        </div>
      </div>
    </main>
  );
}

export default function App() {
  const [page, setPage] = useState("dashboard");
  const [tickets, setTickets] = useState(initialTickets);

  const addTicket = (ticket) => {
    setTickets((prev) => [ticket, ...prev]);
  };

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
}

import { useEffect, useState } from "react";
import Header from "../components/Header.jsx";
import StatCards from "../components/StatCards.jsx";
import StatusDonut from "../components/StatusCards.jsx";
import TicketTable from "../components/TicketTable.jsx";
import TicketDetails from "../components/TicketDetails.jsx";
import { getTickets, reviewTicket } from "../services/api.js";
import { activityText, lastEvent } from "../ticketStatus.js";

const USER = { name: "Lydian Industries, L.", initials: "LR" };
const newestFirst = (a, b) => b.time.localeCompare(a.time);

function buildRows(tickets, view) {
  if (view === "agent") {
    return tickets.flatMap((ticket) =>
      ticket.history
        .filter((h) => h.actor === "Agent")
        .map((h) => ({
          key: ticket.id + h.time,
          time: h.time,
          text: h.text,
          ticket,
        })),
    );
  }

  return tickets
    .filter((t) => view === "all" || t.status === "pending")
    .map((ticket) => ({
      key: ticket.id,
      time: lastEvent(ticket).time,
      text: activityText(ticket),
      ticket,
    }));
}

export default function Dashboard() {
  const [tickets, setTickets] = useState([]);
  const [view, setView] = useState("all");
  const [statusFilter, setStatusFilter] = useState(null);
  const [priorityFilter, setPriorityFilter] = useState("");
  const [query, setQuery] = useState("");
  const [openId, setOpenId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Remember the user's theme preference.
  const [theme, setTheme] = useState(
    () => localStorage.getItem("lri-theme") || "light",
  );

  useEffect(() => {
    localStorage.setItem("lri-theme", theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((current) => (current === "light" ? "dark" : "light"));
  };

  async function loadTickets() {
    try {
      setLoading(true);
      setError("");

      const backendTickets = await getTickets();
      setTickets(backendTickets);
    } catch (err) {
      setError(err.message || "Unable to load tickets.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTickets();
  }, []);

  const counts = { processed: 0, pending: 0, progress: 0 };

  const priorityCounts = {
    P1: 0,
    P2: 0,
    P3: 0,
    P4: 0,
  };

  tickets.forEach((ticket) => {
    if (counts[ticket.status] !== undefined) {
      counts[ticket.status] += 1;
    }

    const priority = String(ticket.priority || "").toUpperCase();

    if (priorityCounts[priority] !== undefined) {
      priorityCounts[priority] += 1;
    }
  });

  const showView = (next) => {
    setView(next);
    setStatusFilter(null);
    setQuery("");
  };

  const showStatus = (status) => {
    setView("all");
    setStatusFilter(status);
  };

  const selectCard = (key) => {
    if (key === "all") showView("all");
    else if (key === "pending") showView("approvals");
    else showStatus(key);
  };

  const needle = query.trim().toLowerCase();

  const rows = buildRows(tickets, view)
    .filter(({ ticket }) => !statusFilter || ticket.status === statusFilter)
    .filter(
      ({ ticket }) =>
        !priorityFilter ||
        String(ticket.priority || "").toUpperCase() === priorityFilter,
    )
    .filter(({ ticket, text }) =>
      [ticket.id, ticket.subject, ticket.requester, ticket.site, text]
        .join(" ")
        .toLowerCase()
        .includes(needle),
    )
    .sort(newestFirst);

  const openTicket = tickets.find((ticket) => ticket.id === openId);

  const review = (ticket, decision, note) => {
    const updated = reviewTicket(ticket, decision, note, USER.name);

    setTickets((all) =>
      all.map((item) => (item.id === updated.id ? updated : item)),
    );
  };

  return (
    <div className="shell" data-theme={theme}>
      <Header
        user={USER}
        pending={tickets
          .filter((ticket) => ticket.status === "pending")
          .reverse()}
        onOpenTicket={setOpenId}
        onSelectView={showView}
        onReset={() => {
          setOpenId(null);
          setPriorityFilter("");
          showView("all");
          loadTickets();
        }}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      <main>
        {loading && (
          <p role="status">Loading tickets from the LRI Helpdesk backend...</p>
        )}

        {error && (
          <div role="alert">
            <p>Unable to load tickets: {error}</p>
            <button type="button" onClick={loadTickets}>
              Try again
            </button>
          </div>
        )}

        {!loading && !error && (
          <>
            <StatCards
              total={tickets.length}
              counts={counts}
              onSelect={selectCard}
            />

            <div className="main-grid">
              <StatusDonut
                total={tickets.length}
                counts={counts}
                selected={statusFilter}
                onSelect={(key) =>
                  key === statusFilter ? showView("all") : showStatus(key)
                }
                priorityCounts={priorityCounts}
                prioritySelected={priorityFilter}
                onPrioritySelect={(key) =>
                  setPriorityFilter((current) => (current === key ? "" : key))
                }
              />
              <TicketTable
                rows={rows}
                view={view}
                onView={showView}
                pendingCount={counts.pending}
                statusFilter={statusFilter}
                onClearStatus={() => showView("all")}
                query={query}
                onQuery={setQuery}
                priorityFilter={priorityFilter}
                onPriorityChange={setPriorityFilter}
                resultCount={rows.length}
                onOpenTicket={setOpenId}
              />
            </div>
          </>
        )}
      </main>

      {openTicket && (
        <TicketDetails
          key={openTicket.id}
          ticket={openTicket}
          onClose={() => setOpenId(null)}
          onReview={review}
        />
      )}
    </div>
  );
}

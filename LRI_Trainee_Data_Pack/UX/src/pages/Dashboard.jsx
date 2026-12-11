import { useState } from "react";
import Header from "../components/Header.jsx";
import StatCards from "../components/StatCards.jsx";
import StatusDonut from "../components/StatusCards.jsx";
import TicketTable from "../components/TicketTable.jsx";
import TicketDetails from "../components/TicketDetails.jsx";
import { getTickets, reviewTicket } from "../services/api.js";
import { activityText, lastEvent } from "../ticketStatus.js";

const USER = { name: "Lydian Industries, L.", initials: "LR" };
const PAGE_SIZE = 6;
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
  const [tickets, setTickets] = useState(getTickets);
  const [view, setView] = useState("all");
  const [statusFilter, setStatusFilter] = useState(null);
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [openId, setOpenId] = useState(null);

  const counts = { processed: 0, pending: 0, progress: 0 };
  tickets.forEach((t) => {
    counts[t.status] += 1;
  });

  const showView = (next) => {
    setView(next);
    setStatusFilter(null);
    setQuery("");
    setPage(1);
  };
  const showStatus = (status) => {
    showView("all");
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
    .filter(({ ticket, text }) =>
      [ticket.id, ticket.subject, ticket.requester, ticket.site, text]
        .join(" ")
        .toLowerCase()
        .includes(needle),
    )
    .sort(newestFirst);
  const pageCount = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  const currentPage = Math.min(page, pageCount);

  const openTicket = tickets.find((t) => t.id === openId);
  const review = (ticket, decision, note) => {
    const updated = reviewTicket(ticket, decision, note, USER.name);
    setTickets((all) => all.map((t) => (t.id === updated.id ? updated : t)));
  };

  return (
    <div className="shell">
      <Header
        user={USER}
        pending={tickets.filter((t) => t.status === "pending").reverse()}
        onOpenTicket={setOpenId}
        onSelectView={showView}
        onReset={() => {
          setTickets(getTickets());
          showView("all");
        }}
      />
      <main>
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
          />
          <TicketTable
            rows={rows.slice(
              (currentPage - 1) * PAGE_SIZE,
              currentPage * PAGE_SIZE,
            )}
            view={view}
            onView={showView}
            pendingCount={counts.pending}
            statusFilter={statusFilter}
            onClearStatus={() => showView("all")}
            query={query}
            onQuery={(q) => {
              setQuery(q);
              setPage(1);
            }}
            page={currentPage}
            pageCount={pageCount}
            resultCount={rows.length}
            onPage={setPage}
            onOpenTicket={setOpenId}
          />
        </div>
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

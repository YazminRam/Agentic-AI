import { useEffect, useRef, useState } from "react";
import Icon from "./Icon.jsx";
import { formatTime, lastEvent } from "../ticketStatus.js";

function Logo() {
  return (
    <svg className="logo" viewBox="0 0 64 42" aria-hidden="true">
      <path d="M2 40 18 15l9 13-7 12z" fill="#6f86ee" />
      <path d="M62 40 46 13 35 30l6 10z" fill="#4456cf" />
      <path d="M12 40 32 3l20 37H40l-8-14-8 14z" fill="#1c1a78" />
      <path d="m32 3 7.5 14-4 4-3.5-5-3.5 5-4-4z" fill="#a5a3f5" />
    </svg>
  );
}

export default function Header({
  user,
  pending,
  onOpenTicket,
  onSelectView,
  onReset,
  theme,
  onToggleTheme,
}) {
  const [menu, setMenu] = useState(null);
  const [seen, setSeen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (!menu) return undefined;

    const onPointer = (e) => !ref.current?.contains(e.target) && setMenu(null);

    const onKey = (e) => e.key === "Escape" && setMenu(null);

    document.addEventListener("pointerdown", onPointer);
    document.addEventListener("keydown", onKey);

    return () => {
      document.removeEventListener("pointerdown", onPointer);
      document.removeEventListener("keydown", onKey);
    };
  }, [menu]);

  const toggle = (name) => {
    setMenu(menu === name ? null : name);
    if (name === "bell") setSeen(true);
  };

  const run = (action) => () => {
    setMenu(null);
    action();
  };

  return (
    <header className="topbar">
      <div className="brand">
        <Logo />
        <span>
          Lydian Ridge
          <br />
          Industries
        </span>
      </div>

      <div className="page-title">
        <h1>LRI SmartDesk AI – Dashboard</h1>
        <p>IT Helpdesk Triage Agent (Agent Manager)</p>
      </div>

      <div className="topbar-actions" ref={ref}>
        <button
          type="button"
          className="icon-btn theme-toggle"
          onClick={onToggleTheme}
          aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
          title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
        >
          <Icon name={theme === "dark" ? "sun" : "moon"} size={23} />
        </button>

        <button
          type="button"
          className="icon-btn"
          aria-expanded={menu === "bell"}
          aria-label={`Notifications, ${pending.length} pending approvals`}
          onClick={() => toggle("bell")}
        >
          <Icon name="bell" size={30} />
          {!seen && pending.length > 0 && <span className="dot" />}
        </button>

        <button
          type="button"
          className="user-btn"
          aria-expanded={menu === "user"}
          aria-label={`Account menu for ${user.name}`}
          onClick={() => toggle("user")}
        >
          <span className="avatar">{user.initials}</span>
          <span className="user-name">{user.name}</span>
          <Icon name="chevron" size={18} strokeWidth={2.4} />
        </button>

        {menu === "bell" && (
          <div className="menu-panel">
            <h2>Waiting for your approval</h2>

            {pending.length === 0 && (
              <p className="menu-panel-empty">
                Nothing is waiting for approval.
              </p>
            )}

            <ul>
              {pending.map((t) => (
                <li key={t.id}>
                  <button type="button" onClick={run(() => onOpenTicket(t.id))}>
                    <strong>{t.subject}</strong>
                    <span>
                      {t.id} · {formatTime(lastEvent(t).time)}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        {menu === "user" && (
          <div className="menu-panel menu-panel-sm">
            <ul>
              <li>
                <button
                  type="button"
                  onClick={run(() => onSelectView("approvals"))}
                >
                  View approvals
                </button>
              </li>
              <li>
                <button
                  type="button"
                  onClick={run(() => onSelectView("agent"))}
                >
                  View agent activity
                </button>
              </li>
              <li>
                <button type="button" onClick={run(onReset)}>
                  Reset demo data
                </button>
              </li>
            </ul>
          </div>
        )}
      </div>
    </header>
  );
}

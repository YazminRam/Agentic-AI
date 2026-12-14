import { useState } from "react";
import { STATUS } from "../ticketStatus.js";

const SIZE = 200;
const WIDTH = 28;
const R = (SIZE - WIDTH) / 2;
const C = 2 * Math.PI * R;
const GAP = 2;

const PRIORITIES = {
  P1: { label: "Critical", color: "#ef647c" },
  P2: { label: "High", color: "#f2a65a" },
  P3: { label: "Medium", color: "#61c2f9" },
  P4: { label: "Low", color: "#a78bfa" },
};

export default function StatusDonut({
  total,
  counts,
  selected,
  onSelect,
  priorityCounts = {},
  prioritySelected = "",
  onPrioritySelect,
}) {
  const [hovered, setHovered] = useState(null);
  const [chartMode, setChartMode] = useState("status");

  const isPriority = chartMode === "priority";

  const chartItems = isPriority
    ? Object.keys(PRIORITIES).map((key) => ({
        key,
        label: PRIORITIES[key].label,
        count: priorityCounts[key] || 0,
        color: PRIORITIES[key].color,
      }))
    : Object.keys(STATUS).map((key) => ({
        key,
        label: STATUS[key].label,
        count: counts[key] || 0,
      }));

  const chartTotal = chartItems.reduce((sum, item) => sum + item.count, 0);
  const active = hovered ?? (isPriority ? prioritySelected : selected);

  const percent = (count) =>
    chartTotal > 0 ? Math.round((count / chartTotal) * 100) : 0;

  let offset = 0;

  const segments = chartItems.map((item) => {
    const length = chartTotal > 0 ? (item.count / chartTotal) * C : 0;
    const segment = { ...item, length, offset };
    offset += length;
    return segment;
  });

  const activeItem = chartItems.find((item) => item.key === active);

  const handleSelect = (key) => {
    if (isPriority) {
      onPrioritySelect?.(key);
    } else {
      onSelect?.(key);
    }
  };

  return (
    <section className="panel status-panel" aria-labelledby="status-title">
      <div className="panel-head">
        <svg
          width="34"
          height="34"
          viewBox="0 0 34 34"
          aria-hidden="true"
          fill="none"
          strokeWidth="8"
        >
          <circle cx="17" cy="17" r="12" stroke="#7c4ff0" />
          <path d="M17 5a12 12 0 0 1 12 12" stroke="#61c2f9" />
          <path d="M5 17A12 12 0 0 1 17 5" stroke="#c2a0f5" />
        </svg>

        <h2 id="status-title">
          {isPriority ? "Ticket Priority" : "Ticket Status"}
        </h2>
      </div>

      <div className="chart-switch" role="group" aria-label="Chart display">
        <button
          type="button"
          className={!isPriority ? "active" : ""}
          aria-pressed={!isPriority}
          onClick={() => {
            setChartMode("status");
            setHovered(null);
          }}
        >
          Status
        </button>

        <button
          type="button"
          className={isPriority ? "active" : ""}
          aria-pressed={isPriority}
          onClick={() => {
            setChartMode("priority");
            setHovered(null);
          }}
        >
          Priority
        </button>
      </div>

      <div className="status-body">
        <div className="donut">
          <svg viewBox={`0 0 ${SIZE} ${SIZE}`} aria-hidden="true">
            <defs>
              <linearGradient id="seg-processed" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stopColor="#1fb8ee" />
                <stop offset="1" stopColor="#3df0cf" />
              </linearGradient>
            </defs>

            <g transform={`rotate(-90 ${SIZE / 2} ${SIZE / 2})`}>
              {segments
                .filter((segment) => segment.length > 0)
                .map((segment) => (
                  <circle
                    key={segment.key}
                    className={
                      isPriority ? "priority-segment" : `seg seg-${segment.key}`
                    }
                    cx={SIZE / 2}
                    cy={SIZE / 2}
                    r={R}
                    fill="none"
                    strokeWidth={WIDTH}
                    stroke={segment.color}
                    opacity={active && active !== segment.key ? 0.35 : 1}
                    strokeDasharray={`${Math.max(
                      segment.length - GAP,
                      1,
                    )} ${C}`}
                    strokeDashoffset={-segment.offset}
                    onMouseEnter={() => setHovered(segment.key)}
                    onMouseLeave={() => setHovered(null)}
                    onClick={() => handleSelect(segment.key)}
                  />
                ))}
            </g>
          </svg>

          <div className="donut-center">
            <strong>
              {active
                ? (activeItem?.count ?? 0)
                : isPriority
                  ? chartTotal
                  : total}
            </strong>
            <span>
              {active ? activeItem?.label : isPriority ? "Tickets" : "Tickets"}
            </span>
          </div>
        </div>

        <ul className="legend">
          {chartItems.map((item) => (
            <li key={item.key}>
              <button
                type="button"
                aria-pressed={
                  isPriority
                    ? prioritySelected === item.key
                    : selected === item.key
                }
                onClick={() => handleSelect(item.key)}
                onMouseEnter={() => setHovered(item.key)}
                onMouseLeave={() => setHovered(null)}
                onFocus={() => setHovered(item.key)}
                onBlur={() => setHovered(null)}
              >
                <span
                  className={
                    isPriority
                      ? "swatch priority-swatch"
                      : `swatch swatch-${item.key}`
                  }
                  style={
                    isPriority ? { backgroundColor: item.color } : undefined
                  }
                />

                <span>{item.label}</span>

                <strong>
                  {item.count} ({percent(item.count)}%)
                </strong>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

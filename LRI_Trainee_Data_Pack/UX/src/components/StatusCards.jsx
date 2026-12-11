import { useState } from 'react';
import { STATUS } from '../ticketStatus.js';

const SIZE = 200;
const WIDTH = 28;
const R = (SIZE - WIDTH) / 2;
const C = 2 * Math.PI * R;
const GAP = 2;

export default function StatusDonut({ total, counts, selected, onSelect }) {
  const [hovered, setHovered] = useState(null);
  const active = hovered ?? selected;
  const percent = (n) => Math.round((n / total) * 100);

  let offset = 0;
  const segments = Object.keys(STATUS).map((key) => {
    const length = (counts[key] / total) * C;
    const segment = { key, length, offset };
    offset += length;
    return segment;
  });

  return (
    <section className="panel status-panel" aria-labelledby="status-title">
      <div className="panel-head">
        <svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true" fill="none" strokeWidth="8">
          <circle cx="17" cy="17" r="12" stroke="#7c4ff0" />
          <path d="M17 5a12 12 0 0 1 12 12" stroke="#61c2f9" />
          <path d="M5 17A12 12 0 0 1 17 5" stroke="#c2a0f5" />
        </svg>
        <h2 id="status-title">Ticket Status</h2>
      </div>

      <div className="status-body">
        <div className="donut">
          <svg viewBox={`0 0 ${SIZE} ${SIZE}`} aria-hidden="true">
            <defs>
              <linearGradient id="seg-processed" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stopColor="#1fb8ee" /><stop offset="1" stopColor="#3df0cf" />
              </linearGradient>
            </defs>
            <g transform={`rotate(-90 ${SIZE / 2} ${SIZE / 2})`}>
              {segments.filter((s) => s.length > 0).map((s) => (
                <circle key={s.key} className={`seg seg-${s.key}`} cx={SIZE / 2} cy={SIZE / 2} r={R}
                  fill="none" strokeWidth={WIDTH} opacity={active && active !== s.key ? 0.35 : 1}
                  strokeDasharray={`${Math.max(s.length - GAP, 1)} ${C}`} strokeDashoffset={-s.offset}
                  onMouseEnter={() => setHovered(s.key)} onMouseLeave={() => setHovered(null)}
                  onClick={() => onSelect(s.key)} />
              ))}
            </g>
          </svg>
          <div className="donut-center">
            <strong>{active ? counts[active] : total}</strong>
            <span>{active ? STATUS[active].label : 'Tickets'}</span>
          </div>
        </div>

        <ul className="legend">
          {Object.entries(STATUS).map(([key, { label }]) => (
            <li key={key}>
              <button type="button" aria-pressed={selected === key} onClick={() => onSelect(key)}
                onMouseEnter={() => setHovered(key)} onMouseLeave={() => setHovered(null)}
                onFocus={() => setHovered(key)} onBlur={() => setHovered(null)}>
                <span className={`swatch swatch-${key}`} />
                <span>{label}</span>
                <strong>{counts[key]} ({percent(counts[key])}%)</strong>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

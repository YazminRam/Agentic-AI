import Icon from './Icon.jsx';

export default function StatCards({ total, counts, onSelect }) {
  const cards = [
    { key: 'all', icon: 'ticket', label: 'Total Tickets', value: total },
    { key: 'processed', icon: 'check', label: 'Processed', value: counts.processed },
    { key: 'pending', icon: 'people', label: 'Pending Approval', value: counts.pending },
  ];
  return (
    <section className="stats" aria-label="Ticket totals">
      {cards.map((c) => (
        <button type="button" key={c.key} className={`panel stat stat-${c.key}`} onClick={() => onSelect(c.key)}>
          <span className="stat-icon"><Icon name={c.icon} size={58} strokeWidth={1.5} /></span>
          <span>
            <span className="stat-label">{c.label}</span>
            <span className="stat-value">{c.value}</span>
          </span>
        </button>
      ))}
    </section>
  );
}
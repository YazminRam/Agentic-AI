import { STATUS } from '../ticketStatus.js';

export const PriorityBadge = ({ value, label }) => (<span className={`pill pill-${value.toLowerCase()}`}>{label ? `${label}: ${value}` : value}</span>);
export const StatusBadge = ({ status }) => <span className={`pill pill-${status}`}>{STATUS[status].badge}</span>;

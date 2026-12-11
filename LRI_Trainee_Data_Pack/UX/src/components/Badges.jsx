import { STATUS } from '../ticketStatus.js';

export const PriorityBadge = ({ value }) => <span className={`pill pill-${value.toLowerCase()}`}>{value}</span>;
export const StatusBadge = ({ status }) => <span className={`pill pill-${status}`}>{STATUS[status].badge}</span>;

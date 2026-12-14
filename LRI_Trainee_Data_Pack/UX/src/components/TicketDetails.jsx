import { useEffect, useRef, useState } from 'react';
import Icon from './Icon.jsx';
import { PriorityBadge, StatusBadge } from './Badges.jsx';
import { formatTime } from '../ticketStatus.js';

const Field = ({ label, children }) => <div><dt>{label}</dt><dd>{children}</dd></div>;

export default function TicketDetails({ ticket, onClose, onReview }) {
  const ref = useRef(null);
  const [note, setNote] = useState('');
  const [error, setError] = useState(false);

  useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);

  const decide = (decision) => {
    if (decision === 'return' && !note.trim()) { setError(true); return; }
    onReview(ticket, decision, note);
    setNote('');
    setError(false);
  };

  return (
    <dialog ref={ref} className="details" aria-labelledby="details-title"
      onCancel={(e) => { e.preventDefault(); onClose(); }}
      onClick={(e) => e.target === ref.current && onClose()}>
      <div className="details-inner">
        <div className="details-head">
          <div>
            <p className="details-id">{ticket.id}</p>
            <h2 id="details-title">{ticket.subject}</h2>
            <div className="details-badges">
  <span className="details-priority">
    <span>Suggested priority</span>
    <PriorityBadge value={ticket.priority} />
  </span>
  <StatusBadge status={ticket.status} />
</div>
          </div>
          <button type="button" className="icon-btn" onClick={onClose} aria-label="Close ticket details"><Icon name="close" size={24} /></button>
        </div>

        <div className="details-body">
          {ticket.status === 'pending' && (
            <div className="review-note">
              <strong>Why this needs approval</strong>
              <ul>{ticket.reviewReasons.map((r) => <li key={r}>{r}</li>)}</ul>
            </div>
          )}

          <h3>Request</h3>
          <p className="description">{ticket.description}</p>
          <dl className="fields">
            <Field label="Requester">{ticket.requester}<small>{ticket.requesterTitle}</small></Field>
            <Field label="Site">{ticket.site}</Field>
            <Field label="Raised">{formatTime(ticket.created)} UTC<small>by {ticket.channel}</small></Field>
            <Field label="Reported priority">{ticket.reportedPriority}</Field>
            {ticket.attachment && <Field label="Attachment">{ticket.attachment}</Field>}
          </dl>

          <h3>Agent triage</h3>
          <dl className="fields">
            <Field label="Category">{ticket.category}</Field>
            <Field label="Service">{ticket.service ?? 'Not identified'}</Field>
            <Field label={ticket.status === 'processed' ? 'Routed to' : 'Suggested team'}>{ticket.groupName}<small>{ticket.group}</small></Field>
            <Field label="Confidence">
              {ticket.confidence}%
              <span className="meter" aria-hidden="true"><span style={{ width: `${ticket.confidence}%` }} /></span>
            </Field>
          </dl>

          <h3>History</h3>
          <ol className="history">
            {ticket.history.map((h) => (
              <li key={h.time + h.text}>
                <span>{h.text}</span>
                {h.note && <q>{h.note}</q>}
                <small>{h.actor} · {formatTime(h.time)} UTC</small>
              </li>
            ))}
          </ol>
        </div>

        {ticket.status === 'pending' && (
          <div className="details-foot">
            <label htmlFor="review-note">Note</label>
            <textarea id="review-note" rows="2" value={note} aria-invalid={error} aria-describedby="note-help"
              onChange={(e) => { setNote(e.target.value); setError(false); }} />
            <p id="note-help" className={error ? 'note-error' : ''} role={error ? 'alert' : undefined}>
              {error ? 'Add a note so the agent knows what to change.' : 'Optional to approve, required to return.'}
            </p>
            <div className="details-actions">
              <button type="button" className="btn-ghost" onClick={() => decide('return')}>Return to agent</button>
              <button type="button" className="btn-main" onClick={() => decide('approve')}>Approve</button>
            </div>
          </div>
        )}
      </div>
    </dialog>
  );
}

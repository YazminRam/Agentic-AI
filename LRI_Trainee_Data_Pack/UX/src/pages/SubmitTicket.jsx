import TicketForm from "../components/TicketForm";
import "../styles/SubmitTicket.css";

function SubmitTicket() {
  return (
    <main className="submit-page">

      <header className="submit-header">
        <h1>LRI SmartDesk AI</h1>

        <p>
          Tell us what you need help with.
          Our AI agent will triage your request.
        </p>
      </header>

      <div className="submit-layout">

        <TicketForm />

        <div className="ai-illustration">
          {/* Robot illustration will go here */}
        </div>

      </div>

    </main>
  );
}

export default SubmitTicket;
import TicketForm from "../components/TicketForm";
import "../styles/SubmitTicket.css";

function SubmitTicket() {
  return (
    <main className="submit-page">
      <div className="container py-5">
        <div className="text-center mb-4">
          <h1 className="submit-page-title">
            LRI SmartDesk AI
          </h1>
          <p className="submit-page-subtitle">
            Tell us what you need help with.
            Our AI agent will triage your request.
          </p>
        </div>
        <div className="row justify-content-center">
          <div className="col-12 col-lg-9">
            <div className="submit-form-card">
              <h2 className="h4 mb-4">
                Submit an IT Support Ticket
              </h2>
              <TicketForm />
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
export default SubmitTicket;
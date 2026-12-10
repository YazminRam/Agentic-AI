import TicketForm from "../components/TicketForm";

function SubmitTicket() {
  return (
    <main className="container py-5">

      <div className="text-center mb-5">
        <h1>LRI SmartDesk AI</h1>

        <p className="text-muted">
          Tell us what you need help with.
          Our AI agent will triage your request.
        </p>
      </div>

      <div className="row justify-content-center">
        <div className="col-12 col-lg-9">

          <div className="card shadow-sm border-0 rounded-4">
            <div className="card-body p-4 p-md-5">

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
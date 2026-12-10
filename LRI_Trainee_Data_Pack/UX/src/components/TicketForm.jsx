import { useState } from "react";
import "../styles/TicketForm.css";

function TicketForm() {
  const [formData, setFormData] = useState({
    email: "",
    subject: "",
    service: "",
    category: "",
    impact: "",
    urgency: "",
    description: "",
  });

  function handleChange(event) {
  const { name, value } = event.target;

  setFormData((previous) => ({
    ...previous,
    [name]: value,
  }));
}

  function handleSubmit(event) {
    event.preventDefault();

    console.log("Ticket information:", formData);

    alert("Ticket form completed! Backend integration coming soon.");
  }

  return (
    <form onSubmit={handleSubmit} className="ticket-form row g-3">

      <div className="col-12">
        <label htmlFor="email" className="form-label">
          Email Address *
        </label>

        <input
          type="email"
          id="email"
          name="email"
          className="form-control"
          placeholder="name@company.com"
          value={formData.email}
          onChange={handleChange}
          required
        />
      </div>

      <div className="col-12">
        <label htmlFor="subject" className="form-label">
          What do you need help with? *
        </label>

        <input
          type="text"
          id="subject"
          name="subject"
          className="form-control"
          placeholder="My VPN keeps disconnecting"
          value={formData.subject}
          onChange={handleChange}
          required
        />
      </div>

      <div className="col-12 col-md-6">
        <label htmlFor="service" className="form-label">
          Related Service *
        </label>

        <select
          id="service"
          name="service"
          className="form-select"
          value={formData.service}
          onChange={handleChange}
          required
        >
          <option value="">Select a service</option>
          <option value="VPN">VPN / Remote Access</option>
          <option value="Email">Email</option>
          <option value="Application">Application</option>
          <option value="Hardware">Hardware</option>
          <option value="Other">Other</option>
        </select>
      </div>

      <div className="col-12 col-md-6">
        <label htmlFor="category" className="form-label">
          Category (Optional)
        </label>

        <select
          id="category"
          name="category"
          className="form-select"
          value={formData.category}
          onChange={handleChange}
        >
          <option value="">Let AI decide</option>
          <option value="Network">Network</option>
          <option value="Security">Security</option>
          <option value="Hardware">Hardware</option>
          <option value="Application">Application</option>
        </select>
      </div>

      <div className="col-12 col-md-6">
        <label htmlFor="impact" className="form-label">
          How much is this affecting your work? *
        </label>

        <select
          id="impact"
          name="impact"
          className="form-select"
          value={formData.impact}
          onChange={handleChange}
          required
        >
          <option value="">Select impact</option>
          <option value="high">I cannot work</option>
          <option value="medium">I can work with difficulty</option>
          <option value="low">Minor inconvenience</option>
        </select>
      </div>

      <div className="col-12 col-md-6">
        <label htmlFor="urgency" className="form-label">
          When do you need help? *
        </label>

        <select
          id="urgency"
          name="urgency"
          className="form-select"
          value={formData.urgency}
          onChange={handleChange}
          required
        >
          <option value="">Select urgency</option>
          <option value="high">Immediately</option>
          <option value="medium">Today</option>
          <option value="low">Not urgent</option>
        </select>
      </div>

      <div className="col-12">
        <label htmlFor="description" className="form-label">
          Additional Details *
        </label>

        <textarea
          id="description"
          name="description"
          className="form-control"
          rows="5"
          placeholder="Describe your issue..."
          value={formData.description}
          onChange={handleChange}
          required
        />
      </div>

      <div className="col-12 text-end">
        <button type="submit" className="btn btn-primary px-4 py-2">
          Submit Ticket
        </button>
      </div>

    </form>
  );
}

export default TicketForm;
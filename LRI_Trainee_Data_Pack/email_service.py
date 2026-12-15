import smtplib
import logging

from email.message import EmailMessage
from email_templates import EMAIL_TEMPLATES


logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self, dry_run=True):

        self.dry_run = dry_run
        #self.smtp_server = SMTP_SERVER
        #self.smtp_port = SMTP_PORT
        #self.username = SMTP_USERNAME
        #self.password = SMTP_PASSWORD
        #self.sender = SENDER_EMAIL

    # -----------------------------------
    # Generate Email From Template
    # -----------------------------------

    def generate_email(self, ticket, template_name):

        if template_name not in EMAIL_TEMPLATES:
            raise ValueError(
                f"Unknown email template: {template_name}"
            )

        template = EMAIL_TEMPLATES[template_name]

        return template.format(
            requester_id=ticket.get("requester_id", ""),
            ticket_number=ticket.get("number", ""),
            ticket_id=ticket.get("number", ""),
            priority=ticket.get("priority", ""),
            default_resolver_group_id=ticket.get(
                "assignment_group", ""
            ),
            missing_information=ticket.get(
                "missing_information", ""
            ),
            short_description=ticket.get(
                "short_description", ""
            ),
            category=ticket.get("category", ""),
            assignment_group=ticket.get(
                "assignment_group", ""
            ),
            subcategory=ticket.get("subcategory", ""),
            service_id=ticket.get("service_id", ""),
            review_reasons=ticket.get(
                "review_reason", ""
            ),
            confidence=ticket.get("confidence", ""),
            approval_id=ticket.get(
                "approval_id", "Not available"
            )
        )

    # -----------------------------------
    # Send Email
    # -----------------------------------

    def send_email(self, recipient, subject, body):

        if self.dry_run:

            print("\n" + "=" * 60)
            print("LRI EMAIL DRY RUN")
            print("=" * 60)

            print("TO:", recipient)
            print("SUBJECT:", subject)

            print("\nEMAIL BODY:")
            print(body)

            print("=" * 60)
            print("STATUS: SIMULATED - EMAIL NOT SENT")
            print("=" * 60)

            return True

            # Only load SMTP settings for real email delivery
            from config.settings import (
                SMTP_SERVER,
                SMTP_PORT,
                SMTP_USERNAME,
                SMTP_PASSWORD,
                SENDER_EMAIL
            )
        
        message = EmailMessage()

        message["From"] = self.sender
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        try:

            with smtplib.SMTP(
                self.smtp_server,
                self.smtp_port,
                timeout=30
            ) as server:

                server.starttls()
                server.login(
                    self.username,
                    self.password
                )

                server.send_message(message)

            logger.info(
                "Email submitted to SMTP server: %s",
                subject
            )

            return True

        except (smtplib.SMTPException, OSError):

            logger.exception(
                "Email submission failed for subject: %s",
                subject
            )

            return False

    # -----------------------------------
    # Notify Requester
    # -----------------------------------

    def notify_requester(self, ticket):

        recipient = "charles.eldridge@accenture.com"

        subject = (
            f"Incident Received: {ticket['number']}"
        )

        body = self.generate_email(
            ticket,
            "ticket_received"
        )

        return self.send_email(
            recipient,
            subject,
            body
        )

    # -----------------------------------
    # Notify Assignment Group
    # -----------------------------------

    def notify_assignment_group(self, ticket):

        recipient = "charles.eldridge@accenture.com"

        subject = (
            f"Action Required: Incident "
            f"{ticket['number']} Assigned"
        )

        body = self.generate_email(
            ticket,
            "group_assignment"
        )

        return self.send_email(
            recipient,
            subject,
            body
        )

    # -----------------------------------
    # Notify Mandatory Reviewer
    # -----------------------------------

    def notify_mandatory_reviewer(self, ticket):

        recipient = "charles.eldridge@accenture.com"

        subject = (
            f"Mandatory Review Required: "
            f"Incident {ticket['number']}"
        )

        body = self.generate_email(
            ticket,
            "mandatory_review"
        )

        return self.send_email(
            recipient,
            subject,
            body
        )
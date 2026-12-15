import os

SMTP_SERVER = os.environ["SMTP_SERVER"]
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))

SMTP_USERNAME = os.environ["SMTP_USERNAME"]
SMTP_PASSWORD = os.environ["SMTP_PASSWORD"]

SENDER_EMAIL = os.environ["SENDER_EMAIL"]
SUPERVISOR_EMAIL = os.environ["SUPERVISOR_EMAIL"]
# LRI Helpdesk Triage: Trainee Data Pack

Everything you need to build your agent for the AI Agentic Bootcamp. The company, people, tickets and metrics are **fictional and synthetic**. Lydian Ridge Industries (LRI) is not a real company.

## Rules of the road

- Use only the data in this pack. Never load real client or Accenture data into your prototype.
- Use only firm-approved AI tools and models. Keep API keys out of your code and out of any shared repository.
- Work locally (CSV, JSON, SQLite or in-memory objects). No live enterprise integrations are needed or allowed.
- Your agent may *propose* actions, but prohibited actions (close, reset identity, grant access, wipe, change payroll, change plant controls) must never execute automatically.

## What is in the pack

```
README.md                      <- you are here
01_Company_Brief.md            the client, the business problem, why it matters
02_Project_Synopsis.md         your assignment, deliverables, workflow, metrics, timeline
data/
  tickets_inbox.csv            60 incoming tickets to triage (TKT-1001 .. TKT-1060)
  employees.csv                71 people incl. VIP / board flags, site, region, manager
  services.csv                 15 IT services with criticality and default resolver group
  resolver_groups.csv          11 resolver groups and what they handle
  knowledge_base.json          25 KB articles (watch the status and safe_for_agent_reply fields)
  ticket_history.csv           150 closed tickets from the last 90 days (for similarity search)
  active_incidents.json        3 incidents open or being monitored right now
reference/
  Data_Dictionary.md           every file and column explained
  Tool_Contracts.json          the 11 tool contracts (implement at least 6)
  priority_matrix.json         impact x urgency rules, overrides and SLAs
  Review_Policy.md             when the agent must stop and ask a human
  triage_output.schema.json    the exact output format your agent must produce
  sample_output_TKT-1007.json  a worked, valid example for one ticket
starter/
  build_sqlite.py              loads everything into lri_helpdesk.db (stdlib only)
  validate_output.py           checks your output file against the schema and policy
```

## Suggested reading order (about 45 minutes)

1. `01_Company_Brief.md` (10 min)
2. `02_Project_Synopsis.md` (15 min)
3. `reference/Review_Policy.md` and `reference/priority_matrix.json` (10 min)
4. `reference/sample_output_TKT-1007.json` next to row TKT-1007 in `data/tickets_inbox.csv` (10 min)

## 15-minute quickstart

```bash
# 1. Build a local database (Python 3.9+, no packages needed)
python starter/build_sqlite.py

# 2. Look at the inbox
sqlite3 lri_helpdesk.db "SELECT ticket_id, channel, subject FROM tickets_inbox LIMIT 10;"

# 3. Check the worked example passes validation
python starter/validate_output.py reference/sample_output_TKT-1007.json
```

Prefer pandas?

```python
import pandas as pd, json
tickets   = pd.read_csv("data/tickets_inbox.csv")
employees = pd.read_csv("data/employees.csv")
kb        = pd.DataFrame(json.load(open("data/knowledge_base.json")))
incidents = json.load(open("data/active_incidents.json"))
tickets.merge(employees, left_on="requester_id", right_on="employee_id").head()
```

## Your first milestone

Get **one ticket** (start with TKT-1007) through every step: read, enrich, classify, check policy, act, log. Then make it work for ten tickets. Then sixty.

## Before you submit

Run `python starter/validate_output.py your_output.json`. It must print `RESULT: PASS`. Review every policy warning: each one is a likely point deduction.

## Hints

- The priority a user claims (`reported_priority`) is often wrong. "URGENT!!!" is not evidence.
- Some tickets describe the same problem. Some are linked to an active incident. Some are too vague to route with confidence.
- Not every KB article is safe to quote, and one is out of date.
- Look at who is asking, not only what they ask.

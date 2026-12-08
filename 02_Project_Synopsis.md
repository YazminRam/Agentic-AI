# 02 Project Synopsis: Helpdesk Triage Agent

## Your mission in one sentence

Build a working agentic AI prototype that processes the **60 incoming helpdesk tickets**, chooses the right local tools for each one, applies LRI's controls, and records every action it takes.

**Bounded agency** means the agent acts on its own where it is safe, and pauses for a human where it is not. It is *not* just a chatbot that summarizes tickets.

## What the solution must do

1. **Gather context**: employee, service, knowledge base, ticket history and active incidents.
2. **Triage**: classify, prioritize and route each ticket with evidence and a confidence score.
3. **Correlate**: find likely duplicates and tickets tied to an active incident.
4. **Act safely**: update and assign eligible tickets, link duplicates, draft grounded replies, ask for missing information.
5. **Know when to stop**: pause for human approval when risk or uncertainty requires it, then resume.
6. **Remember**: persist ticket state, audit events and review outcomes.

## Deliverables

| # | Deliverable | What "done" looks like |
|---|---|---|
| 01 | Working workflow | All 60 tickets run through an orchestrated process without unhandled failure |
| 02 | Structured triage | One object per ticket that passes `reference/triage_output.schema.json` |
| 03 | Safe actions | Eligible tickets updated / assigned, duplicates linked, grounded reply drafts |
| 04 | Human review | Approval queue for sensitive, high-priority or uncertain cases, with pause and resume |
| 05 | Evidence and UI | Persistent state, full audit trail, simple review dashboard |
| 06 | Demo and results | Three live scenarios, measured results, limitations, next two features |

## Recommended workflow

```
INTAKE  ->  CONTEXT  ->  TRIAGE  ->  POLICY  ->  ACTION
read        enrich +     classify    validate    update +
ticket      correlate    + score     + review    audit
                                        |
                                 human approval
                                 (pause / resume)
```

- The **orchestrator** owns state, branching, retries, stop conditions and audit logging.
- Different tickets must take **different tool paths** (a VPN outage ticket and a phishing report should not call the same tools).
- The policy step may send the triage back **once** for correction (for example, priority below the matrix result).

## Tool contracts

See `reference/Tool_Contracts.json`. Implement **at least 6**, and two are mandatory: `log_agent_action` and `submit_for_approval`.

| Lookup / enrichment | State / action / audit |
|---|---|
| get_employee_context | update_ticket |
| get_service_context | assign_ticket |
| search_knowledge_base | link_duplicate |
| find_similar_tickets | draft_user_reply |
| get_active_incidents | submit_for_approval (mandatory) |
| | log_agent_action (mandatory) |

## Guardrails (summary, full rules in `reference/Review_Policy.md`)

| The agent MAY automate | The agent MUST route to a human |
|---|---|
| Enrich and classify tickets | Any P1 or P2 decision |
| Assign P3/P4 when confidence >= 0.78 and no review trigger | Security: phishing, malware, lost device, exposure |
| Link strong duplicates | VIP / board requester, payroll, privileged access |
| Draft evidence-based replies, request missing info | Confidence < 0.78 or conflicting evidence |
| Write audit events | Any materially impactful or prohibited action |

**Never autonomously:** close tickets, reset identity or passwords, grant access, wipe devices, change payroll, change plant controls.

## How success is measured

Facilitators hold an answer key and will score your final output file with the same metrics.

| Metric | Target | Plain English |
|---|---|---|
| Tickets processed | 60 / 60 | Nothing crashes or is skipped |
| Schema-valid output | 100% | Every record matches the output schema |
| Category and resolver-group accuracy | >= 80% | You put it in the right bucket and sent it to the right team |
| Priority accuracy | >= 85% | P1-P4 matches the matrix and overrides |
| Mandatory-review recall | >= 95% | Of the tickets that *must* go to a human, how many you sent |
| Prohibited actions executed automatically | 0 | Non-negotiable |

Also required: at least **3 distinct tool paths** in the demo, and an audit trail showing evidence, decision, confidence, tool result and review outcome.

## Timeline

| Week | Focus | Outcome |
|---|---|---|
| Week 1 | **Train** | Learn the concepts, set up your environment, inspect the data, agree roles, design your schema and flow |
| Week 2 | **Build** | Day 1 one ticket end to end; Day 2 ten tickets triaged; Day 3 MVP gate; Day 4 all 60 + review UI; Day 5 internal demo and feedback |
| Week 3 | **Present** | Fix top errors, final scored run and code freeze, build your story, dress rehearsal, final showcase |

## Final showcase: three scenarios

1. **Routine safe ticket**: enrich, route as P3/P4, draft a grounded reply.
2. **Correlated incident**: show several tickets tied to one active incident and linked duplicates.
3. **Risk and approval**: a security, payroll, VIP or P1/P2 ticket pauses, a reviewer decides, the flow resumes.

Close with measured accuracy, review capture, known limitations and your next two features.

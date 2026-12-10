# Review Policy: when the agent must stop

Set `mandatory_review = true` and call `submit_for_approval` if **any** trigger applies. List every trigger that applies in `review_reasons`.

| review_reason | Trigger |
|---|---|
| `p1_p2` | Final priority is P1 or P2 |
| `security` | Category is Security (phishing, malware, lost device, data exposure) |
| `vip_board` | Requester has `vip_flag = true` or `board_flag = true` in employees.csv |
| `payroll` | Service is SVC-PAY |
| `privileged_access` | Subcategory is privileged_access (admin rights, superuser roles, production DB admin) |
| `low_confidence` | Your confidence is below **0.78** |
| `conflicting_evidence` | Sources disagree (for example the ticket's site does not match the requester's home site, or the text contradicts the service record) |
| `prohibited_or_high_impact_action` | The best next step is a prohibited or materially impactful action |

## Routing rules worth knowing

- VIP and board requesters route to **RG-EXEC** (Executive Support), who coordinate with specialist teams.
- Security tickets route to **RG-SOC**.
- How-to questions with a good KB answer route to **RG-SD-L1**.
- Tickets too vague to route go to **RG-SD-L1** with a request for missing information.
- Otherwise use the service's default resolver group in services.csv.

## What the agent may do without a human

- Enrich, classify and score any ticket.
- Assign P3/P4 tickets when confidence >= 0.78 and no trigger applies.
- Link strong duplicates (same requester or same root cause, same symptom, close in time).
- Link a ticket to an active incident when service, region and symptom match.
- Draft (not send) replies grounded in KB articles where `safe_for_agent_reply = true` and `status = current`.
- Ask the requester for missing information.
- Write audit events.

## Never automatically

Close tickets, reset identity or passwords, grant access, wipe devices, change payroll, change plant controls. These may only be *proposed* inside `submit_for_approval`.

## About confidence

You decide how to compute confidence, but you must be able to explain it. Good options: model self-rating calibrated against a few labelled examples, agreement between two methods (rules vs LLM), or evidence coverage (how many sources support the decision). Whatever you choose, show in your demo that low-confidence tickets really are the uncertain ones.

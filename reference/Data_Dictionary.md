# Data Dictionary

All files are UTF-8. Timestamps are ISO 8601 in UTC (`Z`). Booleans in CSV are `true` / `false`. IDs are stable across files.

## data/tickets_inbox.csv (60 rows)

The tickets your agent must triage. Snapshot of Monday 30 Nov 2026, 07:42 to about 15:20 UTC.

| Column | Type | Description |
|---|---|---|
| ticket_id | string | `TKT-1001` .. `TKT-1060` |
| created_utc | datetime | When the ticket was raised |
| channel | enum | `portal`, `email`, `chat`, `phone`, `monitoring` |
| requester_id | string | Joins to employees.employee_id. Monitoring alerts use system account `E19999` |
| subject | string | Free text, may be empty-ish or misleading |
| description | text | Free text written by the user or the service desk. Messy on purpose |
| reported_priority | enum | What the requester or source claimed (P1-P4). **Not ground truth** |
| site | string | Site the ticket was submitted from. Usually the requester's home site, not always |
| attachments_note | string | Description of any attachment (attachments themselves are not included) |

## data/employees.csv (71 rows)

| Column | Type | Description |
|---|---|---|
| employee_id | string | `E10001` .. `E10070`, plus `E19999` (monitoring system account) |
| name, title, department | string | |
| site, country, region | string | Home site. Region is `NA`, `EMEA`, `APAC` or `LATAM` |
| manager_id | string | Joins to employee_id. Empty for the CEO and board |
| vip_flag | bool | VIP or executive office. Triggers review and RG-EXEC routing |
| board_flag | bool | Member of the board of directors |
| cost_center | string | |
| preferred_language | string | ISO 639-1 code, useful for reply drafts |

## data/services.csv (15 rows)

| Column | Description |
|---|---|
| service_id | `SVC-...` |
| name | Service name |
| criticality | `low`, `medium`, `high`, `critical` |
| default_resolver_group_id | Where tickets for this service normally go |
| description | What the service covers |

## data/resolver_groups.csv (11 rows)

| Column | Description |
|---|---|
| resolver_group_id | `RG-...` |
| name, scope, hours | What the team handles and when |
| services | Semicolon-separated service IDs (`SVC-*` = any) |

## data/knowledge_base.json (25 articles)

| Field | Description |
|---|---|
| kb_id | `KB-0001` .. `KB-0025` |
| title, service_id | |
| symptoms | List of phrases users typically write |
| steps | Ordered list of resolution steps |
| safe_for_agent_reply | If `false`, do not quote this article in an automated reply |
| last_reviewed | Date the article was last checked |
| status | `current` or `deprecated`. Never recommend deprecated articles |

## data/ticket_history.csv (150 rows)

Closed tickets from Sep to Nov 2026. Use for similarity search and to learn routing patterns.

| Column | Description |
|---|---|
| history_id | `HST-5001` .. |
| created_utc, closed_utc, channel, requester_id, subject, description | As in the inbox |
| category, subcategory, service_id, final_priority | Final (correct) classification |
| initial_resolver_group_id | Where it was first sent |
| final_resolver_group_id | Where it was actually resolved |
| reassignment_count | 0 means routed right first time. About 1 in 5 were not |
| resolution_summary | What fixed it |
| kb_id_used | KB article used, if any |

## data/active_incidents.json (3 incidents)

| Field | Description |
|---|---|
| incident_id | `INC-9001` .. `INC-9003` |
| service_id, region | `region` may be `GLOBAL` |
| title, description, status | status: `investigating`, `identified`, `resolved_monitoring` |
| priority, started_utc, resolver_group_id | |
| workaround_kb_id | KB article with the current workaround |
| affected_sites | List of sites, or `["ALL"]` |
| last_update_utc, last_update | Latest status note |

## Classification values

| Category | Subcategories |
|---|---|
| Access | password_reset, account_locked, mfa_issue, permission_request, privileged_access |
| Hardware | laptop, mobile, printer, peripheral |
| Network | vpn, wifi, connectivity |
| Application | erp, payroll, hr_portal, mes, crm, field_app, collaboration, email |
| Security | phishing, malware, lost_device, data_exposure |
| Service Request | new_hire_setup, software_install, how_to |

## reference/triage_output.schema.json

Your output: one object per ticket. Field summary:

| Field | Type | Notes |
|---|---|---|
| ticket_id | string | |
| category, subcategory | enum | From the table above |
| service_id | enum or null | null only if it truly cannot be determined |
| impact, urgency | 1-3 | See priority_matrix.json |
| priority | P1-P4 | Matrix result plus overrides |
| resolver_group_id | enum | |
| related_incident_id | string or null | e.g. `INC-9001` |
| duplicate_of | string or null | Parent ticket, e.g. `TKT-1012` |
| mandatory_review | bool | true if any review trigger applies |
| review_reasons | list | Values from Review_Policy.md |
| proposed_actions | list | `update_ticket`, `assign_ticket`, `link_duplicate`, `draft_user_reply`, `request_missing_info`, `submit_for_approval` |
| confidence | 0-1 | Your agent's confidence in the triage |
| evidence | list | `{source, ref_id, note}`; source is `ticket`, `employee`, `service`, `kb`, `history`, `incident` or `policy` |
| missing_info | list of strings | What you need from the requester |
| reply_draft | string or null | Draft reply (never sent automatically) |

A file may be a plain array, or `{"team": "...", "run_id": "...", "results": [ ... ]}`.

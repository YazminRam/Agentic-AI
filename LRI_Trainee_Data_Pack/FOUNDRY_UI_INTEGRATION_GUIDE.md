# LRI SmartDesk AI: Foundry and UI Integration Handoff

**Status:** UI development handoff, 10 December 2026  
**Environment:** Synthetic training prototype only  
**Repository:** `AshGasAccenture/Agentic-AI-Bootcamp`  
**Feature branch:** `feature/foundry-tool-contracts` (confirm branch and push status locally before sharing)

## 1. What is ready

- Microsoft Foundry project: `AI-Agentic-Training-proj`.
- Test agent: `LRI-Helpdesk-Tools-Test`, **version 2**, model deployment `gpt-6.1-sol`.
- Six function **definitions registered**: `get_employee_context`, `search_knowledge_base`, `find_similar_tickets`, `get_active_incidents`, `submit_for_approval`, `log_agent_action`.
- **Four read-only function calls demonstrated end to end**: Foundry requested each function, the local Python dispatcher executed it, returned results, and wrote audit events.
- Python batch orchestrator processed **60/60** synthetic tickets; the output validator reported **0 schema errors and 0 policy warnings**. This does not establish scored answer-key accuracy.
- Automated local tests passed, including contract registry, adapters, and two dispatcher security tests.

## 2. Architecture and responsibility boundaries

```text
UI (framework TBD)
   |  authenticated requests (future backend API)
   v
Python backend (NOT YET IMPLEMENTED AS AN HTTP SERVICE)
   |-- Ticket state / approvals / audit (local SQLite + JSONL prototype)
   |-- agent.py: ticket triage orchestration and deterministic policy
   |-- Foundry model: classification, impact and urgency assessment
   `-- Foundry test agent: function-call requests
         |-- foundry_tool_registry.py: tool definitions from Tool_Contracts.json
         |-- foundry_tool_dispatcher.py: validates/dispatches local tool calls
         `-- foundry_tool_adapters.py: official tool inputs -> existing engines
               |-- agent_tools.py (employee, audit, approval)
               |-- knowledge_engine.py
               |-- similar_ticket_engine.py
               `-- incident_engine.py
```

**Critical:** Registering a function in Foundry does **not** host or execute the local Python function. The running Python application must handle `function_call` messages and send `function_call_output` responses. The browser must not connect directly to SQLite or hold Azure credentials.

## 3. Verified read-only tools and examples

| Tool | Example arguments | Returned data |
|---|---|---|
| `get_employee_context` | `{"requester_id":"E10023"}` | Employee ID, abbreviated name, department, site, region, manager, VIP/board flags |
| `search_knowledge_base` | `{"query":"intermittent VPN disconnects","service_id":"SVC-VPN","top_k":3}` | KB ID, title, score, current/deprecated status, safe-for-reply flag |
| `find_similar_tickets` | `{"query":"VPN keeps disconnecting every few minutes","lookback_days":365,"top_k":5}` | History reference ID, similarity, final resolver group, resolution summary |
| `get_active_incidents` | `{"service_id":"SVC-VPN","region":"EMEA"}` | Active incident ID, title, status, priority, workaround KB ID |

**Observed example:** E10023 had `vip_flag=false`, `board_flag=false`. The KB search returned KB-0004 and KB-0005 as current/safe, and KB-0025 as deprecated/unsafe. Similar-ticket lookup included HST-5001; incident lookup returned INC-9001 as investigating/P2. The agent correctly treated the incident as a candidate, not a confirmed ticket link.

**Safety:** KB metadata may mention deprecated articles; their restricted troubleshooting steps must not be supplied as user guidance. Similarity scores are heuristic, not calibrated probabilities. The incident priority is not automatically the ticket priority.

## 4. Audit and approval: precise status

- `log_agent_action` is **registered** as a Foundry function but direct model-supplied audit writes are **blocked** (`AUDIT_MANAGED_BY_DISPATCHER`). The dispatcher writes audit records with trusted run and ticket context for read-only tool executions.
- `submit_for_approval` is **registered** but direct model-initiated submissions are **blocked** (`POLICY_VALIDATION_REQUIRED`). A separate trusted Python approval path exists; it must only be called after independent policy checks.
- Local approval queue supports pending requests and duplicate prevention. **Reviewer decision UI, approval/rejection persistence, safe action execution and pause/resume are not yet implemented or verified end to end.**
- Do not accept `mandatory_review=true` from the UI or model as proof that an action is authorized. Never auto-close tickets, reset passwords, grant access, modify payroll, wipe devices, or change plant controls.

## 5. UI contract: proposed, not implemented

The UI team can build mock services against these **proposed** endpoints. The actual backend framework is not selected yet.

| Proposed endpoint | Request / response responsibility |
|---|---|
| `GET /api/tickets` | Paginated ticket list with status, priority, review flag |
| `GET /api/tickets/{id}` | Ticket detail and latest triage evidence |
| `POST /api/tickets` | Validated new synthetic ticket; server generates ticket ID and derives requester identity from session |
| `POST /api/tickets/{id}/triage` | Start/retry triage through the existing Python orchestrator; return run ID and state |
| `GET /api/dashboard` | Server-calculated counts by actual state, not mockup numbers |
| `GET /api/approvals` | Pending approval list and reason codes |
| `POST /api/approvals/{id}/decision` | **Future protected operation:** authenticated reviewer decision, authorization check, idempotency and audit |
| `GET /api/activity` | Read-only audit events scoped to authorized users |

**Illustrative new-ticket request** (not a currently supported endpoint):

```json
{
  "subject": "VPN keeps disconnecting",
  "description": "VPN drops every few minutes during month-end work.",
  "service_id": null,
  "reported_priority": "P3"
}
```

Service should be optional with an **“I'm not sure”** choice. Reported priority is user input, **not** the final calculated priority. Ticket creation must not trust client-supplied employee IDs or approval flags.

**Illustrative ticket-summary response** (not a live API result):

```json
{
  "ticket_id": "TKT-1007",
  "subject": "VPN keeps dropping",
  "service_id": "SVC-VPN",
  "priority": "P2",
  "resolver_group_id": "RG-NET",
  "mandatory_review": true,
  "approval_status": "pending"
}
```

Dashboard counts must distinguish *requires review* from *currently pending approval* and identify denominators for percentages.

## 6. Setup and reproducibility

1. Clone the team repository and check out the agreed feature branch; do not overwrite the team's base branch.
2. Create/activate a Python virtual environment and install `requirements.txt`.
3. Authenticate with `az login` using an account authorized for the Foundry project.
4. In PowerShell, set the deployment for the current session:
   ```powershell
   $env:FOUNDRY_MODEL_DEPLOYMENT = "gpt-6.1-sol"
   ```
5. Ensure `foundry_client.py` points to the intended project endpoint. Do not commit API keys or tokens.
6. Run local tests:
   ```powershell
   python -m pytest -v
   ```
7. For the direct Foundry tool-call integration test, from the repository root:
   ```powershell
   $env:PYTHONPATH = (Get-Location).Path
   python tests/integration/test_foundry_tools.py
   ```
8. To validate saved synthetic batch output:
   ```powershell
   python starter/validate_output.py triage_output.json
   ```

The local dispatcher requires the synthetic data pack and state files to be available in the expected paths. It is **not** a remotely hosted service. Do not run approval-reset scripts against a shared queue.

## 7. Immediate UI-team handoff checklist

- [x] Foundry test agent version 2 and six contract-driven definitions created.
- [x] Four read-only tool requests executed through Foundry with audit events.
- [x] Unauthorized model-driven approval and direct audit writes blocked in local tests.
- [x] 60-ticket Python workflow completed with validator PASS.
- [ ] Confirm teammates have Foundry project access and the selected agent version.
- [ ] Choose backend host/framework and deploy a **reachable** Python tool-execution service.
- [ ] Implement the proposed ticket/dashboard API and persist application state.
- [ ] Implement authenticated reviewer decisions and safe resume behavior.
- [ ] Verify output contract compliance and full end-to-end UI tests.
- [ ] Commit/push current adapter, registry, dispatcher, tests, and handoff documentation; request team review.

## 8. Suggested team demonstration

1. Run the four-tool read-only Foundry scenario, show actual tool calls and audit event IDs.
2. Show deprecated KB metadata is not treated as usable troubleshooting guidance.
3. Show the model cannot directly submit an approval or forge an audit entry.
4. Demonstrate the 60-ticket validator output (60 records, zero schema errors/warnings).
5. Clearly state that the UI API and reviewer decision/resume workflow are **next implementation steps**.

## 9. Source of truth

- `reference/Tool_Contracts.json`: required tool names, inputs and outputs.
- `reference/Review_Policy.md`: mandatory review triggers and prohibited actions.
- `reference/triage_output.schema.json`: exact triage record schema.
- `foundry_tool_registry.py`, `foundry_tool_dispatcher.py`, `foundry_tool_adapters.py`: Foundry integration code.
- `agent.py`: existing successful batch orchestrator.
- `tests/` and `tests/integration/`: local and Foundry test coverage.

**Known limitations:** This document is a handoff based on reported successful tests and supplied code/configuration, not a claim that the UI API, hosted tool service, full reviewer lifecycle, or hidden answer-key grading are complete.

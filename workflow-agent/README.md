# Workflow Agent

An AI intake agent for internal company workflows. An employee describes a problem in
plain English — *"I forgot to clock out on Tuesday"* — and the agent identifies the right
request type, looks up what it can, asks only for what's genuinely missing, checks it
against policy, and files it to the right queue with the right approver.

Covers four areas out of the box: **sales**, **IT services**, **HR corrections**, and
**time corrections** — 16 workflows in total.

Built on the Claude API (`claude-opus-5`) using the Anthropic SDK's tool runner.

---

## Why this shape

Most internal request portals fail the same way: the employee has to know which of 40
forms to open, and then fill in fields that the company already knows. This agent inverts
that — the employee describes the problem, and the agent does the form-finding, the
lookups, and the policy check.

Three design decisions carry most of the weight:

**The catalog is data, not code.** Every workflow — its fields, its queue, its approver,
its SLA — is a `WorkflowDef` in `workflow_agent/catalog.py`. Adding a 17th workflow is
appending a dataclass. The agent, the tools, and the UI pick it up with no changes.

**Policy is evaluated in Python, not by the model.** Discount thresholds, pay-period
locks, and restricted-system rules run as deterministic functions that return
`Finding`s. The model decides *what the employee wants*; the code decides *what the rules
allow*. A model that hallucinates a discount threshold can't approve a bad discount,
because `submit_request` re-runs the check and refuses to file.

**The employee identity is bound to the session, not passed as an argument.** The agent
can look coworkers up, but `submit_request` always files as the signed-in user — there is
no tool parameter that lets it file on someone else's behalf.

---

## Running it

```bash
cd workflow-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export ANTHROPIC_API_KEY=sk-ant-...    # or copy .env.example to .env
streamlit run app.py
```

Then open http://localhost:8501.

The sidebar has a demo-user switcher — sign in as a store associate, an account executive,
or a manager and the agent's context changes with it. The **Filed requests** tab shows
everything that's been filed, with a control to simulate the downstream system moving a
ticket through its states. The **Workflow catalog** tab browses every workflow, its fields,
and its policy notes; both of those tabs work without an API key.

### Tests

```bash
pytest
```

64 tests, no API key or network needed. The agent-loop tests in `tests/test_agent.py` run
the real tool runner and the real tools against a mocked HTTP transport, so tool
execution and result handling are covered without spending tokens.

---

## How a conversation goes

> **Employee:** I forgot to clock out on Tuesday and my hours are short.

1. `list_workflows(domain="time")` → finds `time.missed_punch`
2. `describe_workflow("time.missed_punch")` → needs work date, punch type, correct time, reason
3. `get_time_punches(...)` → the timeclock already shows Tuesday missing its clock-out, so
   the agent doesn't ask which date or which punch
4. Asks the one thing it can't know: *what time did you actually leave?*
5. `check_request(...)` → no blocks, routes to Timekeeping, manager approves
6. Shows the employee the filled-in request and waits for a yes
7. `submit_request(...)` → **REQ-TIME-0001**, Timekeeping queue, pending Marcus Hale, due in 24h

If that Tuesday had been 45 days ago, step 5 would have returned an escalation instead:
the pay period is locked, so the request re-routes to HR Payroll as an off-cycle
adjustment — and the agent tells the employee that's what happened.

---

## Architecture

```
app.py                       Streamlit UI — chat, filed requests, catalog browser
workflow_agent/
├── agent.py                 System prompt + tool-runner loop; returns text and tool calls
├── tools.py                 The 10 tools, bound to a service container
├── catalog.py               16 workflow definitions + the policy rules  ← start here
├── models.py                WorkflowDef, FieldDef, Finding, Request, Employee …
├── services.py              Service container: which backends this session talks to
├── store.py                 SQLite request store (also the TicketingBackend)
└── backends/
    ├── base.py              Protocols: Directory, Timekeeping, CRM, Ticketing
    └── mocks.py             In-memory implementations used today
```

### The tools

| Tool | What it does |
|---|---|
| `list_workflows` | Browse the catalog, optionally by domain |
| `describe_workflow` | Exact fields, routing, and policy notes for one workflow |
| `whoami` | Signed-in employee and their manager |
| `lookup_employee` | Resolve a coworker by name, email, ID, title, or department |
| `get_time_punches` | Read the timeclock — what was actually recorded |
| `find_deals` | CRM deals, for discount and commission requests |
| `check_request` | Dry run: missing fields, policy findings, where it would route |
| `submit_request` | File it — re-validates, and refuses if anything blocks |
| `list_my_requests` | What this employee has already filed (duplicate check) |
| `get_request` | Full detail and status history for one request |

### Policy findings

Every policy rule returns findings at one of three levels:

| Level | Meaning | Effect |
|---|---|---|
| `block` | Can't be filed as described | `submit_request` refuses and explains why |
| `approval` | Valid, but needs a specific approver | Overrides the workflow's default approver |
| `note` | Worth saying, nothing changes | May still re-queue (a P1 incident does) |

Examples that ship today: discounts above 15/25/40% climb an approval ladder and above 60%
are blocked outright; time corrections older than 30 days re-route to payroll; temporary
access without an end date is blocked; admin access and restricted systems pull in a
security review; payroll shortfalls over $1,000 escalate to the Payroll Director; direct
deposit changes require identity verification.

---

## Extending it

**Add a workflow** — append a `WorkflowDef` to `WORKFLOWS` in `catalog.py`. That's it.

**Add a policy rule** — write a function taking `(fields, ctx)` and returning `list[Finding]`,
then register it in `POLICY_CHECKS` under the workflow ID.

**Connect a real system** — the backends sit behind protocols in `backends/base.py`. A
Workday adapter that satisfies `DirectoryBackend`, or a ServiceNow adapter that satisfies
`TicketingBackend`, drops into `build_services()` with nothing else changing. The mocks in
`backends/mocks.py` show the shape each one needs to return.

**Change the model or effort** — `WORKFLOW_AGENT_MODEL` and `WORKFLOW_AGENT_EFFORT`, or the
sidebar slider. Effort defaults to `medium`, which is a good balance for interactive
intake; raise it if you add workflows with more intricate policy interactions.

---

## What's real and what's mocked

**Real:** the agent loop, the tool definitions and their execution, the catalog, every
policy rule, the SQLite request store with its status history, and the routing logic.

**Mocked:** the employee directory, timeclock, and CRM are in-memory fixtures in
`backends/mocks.py` (6 employees, 3 deals, a generated punch history with one deliberately
missing clock-out). Filed requests land in local SQLite rather than a real service desk.

Nothing about the mocking leaks into the agent — swapping in real adapters is a
`build_services()` change.

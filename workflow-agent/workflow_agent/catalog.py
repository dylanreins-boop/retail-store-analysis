"""The workflow catalog — every request type the agent can intake and route.

Adding a workflow is a data change, not a code change: append a `WorkflowDef` to
`WORKFLOWS` and, if it needs rules beyond "are the required fields present",
register a check in `POLICY_CHECKS`.

Policy checks return `Finding`s at three levels:

* ``block``    — the request cannot be filed as described; the agent must fix it first.
* ``approval`` — the request is valid but needs a specific approver beyond the default.
* ``note``     — worth telling the employee, but nothing changes.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from .models import FieldDef, Finding, PolicyCheck, PolicyContext, WorkflowDef

DOMAINS: dict[str, str] = {
    "sales": "Sales — deal desk, quoting, territory, and commission requests",
    "it": "IT services — access, hardware, incidents, and account issues",
    "hr": "HR corrections — payroll, personal data, balances, and job data",
    "time": "Time and attendance — punches, shift corrections, overtime, scheduling",
}

# Systems that require a security review before access is granted.
RESTRICTED_SYSTEMS = {
    "production database",
    "payroll system",
    "customer pii export",
    "finance data warehouse",
    "admin console",
}

# Time corrections older than this fall into a closed pay period.
PAY_PERIOD_LOCK_DAYS = 30

# Discount authority ladder: (minimum percent, approver role).
DISCOUNT_LADDER: tuple[tuple[float, str], ...] = (
    (40.0, "VP Sales"),
    (25.0, "Sales Director"),
    (15.0, "Sales Manager"),
)
MAX_DISCOUNT_PERCENT = 60.0


def _as_date(value: Any) -> date | None:
    """Best-effort ISO date parse. Returns None when the value isn't a usable date."""
    if isinstance(value, date):
        return value
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def _as_float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None
    cleaned = value.strip().replace("$", "").replace(",", "").replace("%", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


# --------------------------------------------------------------------------
# Field definitions
# --------------------------------------------------------------------------

_REASON = FieldDef("reason", "Why the change is needed, in the employee's own words", type="text")
_WORK_DATE = FieldDef(
    "work_date", "The calendar date the work happened (YYYY-MM-DD)", type="date", example="2026-08-11"
)

WORKFLOWS: tuple[WorkflowDef, ...] = (
    # ---------------------------------------------------------------- sales
    WorkflowDef(
        id="sales.discount_approval",
        domain="sales",
        label="Deal discount approval",
        description=(
            "Request approval to sell below list price. Use this when a deal needs a "
            "discount larger than the rep can authorize on their own."
        ),
        fields=(
            FieldDef("deal_id", "CRM deal identifier", example="DEAL-4417"),
            FieldDef("discount_percent", "Requested discount off list price", type="number", example="22"),
            FieldDef("justification", "Competitive or business reason for the discount", type="text"),
            FieldDef("close_date", "Expected close date", type="date", required=False),
        ),
        queue="Deal Desk",
        approver_role="Sales Manager",
        system="crm",
        sla_hours=8,
        policy_notes=(
            "Discounts up to 15% are approved by the Sales Manager; above 25% by a Sales Director; "
            f"above 40% by the VP Sales. Anything above {MAX_DISCOUNT_PERCENT:.0f}% cannot be filed.",
        ),
    ),
    WorkflowDef(
        id="sales.quote_request",
        domain="sales",
        label="Quote request",
        description="Ask the deal desk to build a formal customer quote.",
        fields=(
            FieldDef("customer_name", "Customer or account name"),
            FieldDef("products", "Products or SKUs to quote", type="text"),
            FieldDef("quantity", "Number of units or seats", type="number"),
            FieldDef("needed_by", "Date the quote is needed", type="date"),
            FieldDef("special_terms", "Non-standard terms to include", type="text", required=False),
        ),
        queue="Deal Desk",
        system="crm",
        sla_hours=24,
    ),
    WorkflowDef(
        id="sales.lead_reassignment",
        domain="sales",
        label="Lead or account reassignment",
        description="Move a lead or account to a different owner or territory.",
        fields=(
            FieldDef("account_or_lead", "Account or lead name/ID to move"),
            FieldDef("current_owner", "Who owns it today"),
            FieldDef("requested_owner", "Who should own it"),
            FieldDef("reason", "Why it should move", type="text"),
        ),
        queue="Sales Operations",
        approver_role="Sales Manager",
        system="crm",
        sla_hours=24,
    ),
    WorkflowDef(
        id="sales.commission_dispute",
        domain="sales",
        label="Commission dispute",
        description="Dispute a commission amount on a paid or pending statement.",
        fields=(
            FieldDef("pay_period_end", "End date of the commission period", type="date"),
            FieldDef("deal_id", "Deal the commission relates to", example="DEAL-4417"),
            FieldDef("expected_amount", "Amount the rep expected", type="number"),
            FieldDef("received_amount", "Amount actually paid", type="number"),
            FieldDef("explanation", "How the expected amount was calculated", type="text"),
        ),
        queue="Sales Compensation",
        approver_role="Sales Finance",
        system="crm",
        sla_hours=72,
    ),
    # ------------------------------------------------------------------- it
    WorkflowDef(
        id="it.access_request",
        domain="it",
        label="System access request",
        description="Request access to an application, system, or shared resource.",
        fields=(
            FieldDef("system_name", "Application or system to access", example="Salesforce"),
            FieldDef(
                "access_level",
                "Level of access needed",
                type="enum",
                choices=("read", "write", "admin"),
            ),
            FieldDef("business_justification", "Why the access is needed for the job", type="text"),
            FieldDef(
                "duration",
                "Whether access is ongoing or time-boxed",
                type="enum",
                choices=("permanent", "temporary"),
            ),
            FieldDef(
                "end_date",
                "Date temporary access should expire (required when duration is temporary)",
                type="date",
                required=False,
            ),
        ),
        queue="IT Service Desk",
        approver_role="Manager",
        system="ticketing",
        sla_hours=24,
        policy_notes=(
            "Access to production databases, payroll, admin consoles, and any system holding "
            "customer PII requires a security review in addition to manager approval.",
            "Temporary access must carry an end date.",
        ),
    ),
    WorkflowDef(
        id="it.hardware_request",
        domain="it",
        label="Hardware request",
        description="Request a laptop, monitor, phone, or other equipment.",
        fields=(
            FieldDef(
                "item_type",
                "Type of equipment",
                type="enum",
                choices=("laptop", "monitor", "headset", "phone", "docking station", "other"),
            ),
            FieldDef("reason", "Why the equipment is needed", type="text"),
            FieldDef("needed_by", "Date it is needed", type="date"),
            FieldDef("shipping_location", "Where to send it", example="Phoenix — Store 118"),
        ),
        queue="IT Asset Management",
        approver_role="Manager",
        system="ticketing",
        sla_hours=72,
    ),
    WorkflowDef(
        id="it.incident",
        domain="it",
        label="IT incident",
        description="Report something that is broken, down, or behaving incorrectly.",
        fields=(
            FieldDef("affected_system", "System, app, or device affected", example="Point of Sale terminal 3"),
            FieldDef("symptom_description", "What is happening, including error text", type="text"),
            FieldDef("started_at", "When the problem started", type="string", example="2026-08-13 09:15"),
            FieldDef(
                "impact",
                "Who is affected",
                type="enum",
                choices=("just me", "my team", "whole site", "customers"),
            ),
            FieldDef("workaround_tried", "Anything already tried", type="text", required=False),
        ),
        queue="IT Service Desk",
        system="ticketing",
        sla_hours=4,
        policy_notes=("Incidents affecting customers or a whole site are treated as priority 1.",),
    ),
    WorkflowDef(
        id="it.account_unlock",
        domain="it",
        label="Account unlock or password reset",
        description="Regain access to a locked account or reset a password.",
        fields=(
            FieldDef("account_system", "Which account is locked", example="Windows domain"),
            FieldDef("error_message", "Exact error shown", required=False),
            FieldDef("last_successful_login", "Roughly when it last worked", required=False),
        ),
        queue="IT Service Desk",
        system="ticketing",
        sla_hours=1,
    ),
    # ------------------------------------------------------------------- hr
    WorkflowDef(
        id="hr.payroll_correction",
        domain="hr",
        label="Payroll correction",
        description="Correct an error in pay — missing hours, wrong rate, missing bonus, bad deduction.",
        fields=(
            FieldDef("pay_period_end", "End date of the affected pay period", type="date"),
            FieldDef(
                "issue_type",
                "Nature of the payroll error",
                type="enum",
                choices=(
                    "missing hours",
                    "wrong pay rate",
                    "missing bonus or commission",
                    "incorrect deduction",
                    "other",
                ),
            ),
            FieldDef("expected_amount", "Gross amount the employee expected", type="number"),
            FieldDef("received_amount", "Gross amount actually received", type="number"),
            FieldDef("explanation", "How the expected amount was calculated", type="text"),
        ),
        queue="HR Payroll",
        approver_role="Payroll Manager",
        system="hris",
        sla_hours=48,
        policy_notes=(
            "Shortfalls over $1,000 are escalated to the Payroll Director and may be paid off-cycle.",
        ),
    ),
    WorkflowDef(
        id="hr.personal_info_update",
        domain="hr",
        label="Personal information update",
        description="Update name, address, contact details, emergency contact, or direct deposit.",
        fields=(
            FieldDef(
                "field_to_update",
                "Which detail is changing",
                type="enum",
                choices=(
                    "legal name",
                    "preferred name",
                    "home address",
                    "phone number",
                    "emergency contact",
                    "direct deposit",
                ),
            ),
            FieldDef("new_value", "The corrected value", type="text"),
            FieldDef("effective_date", "When the change takes effect", type="date"),
        ),
        queue="HR Operations",
        system="hris",
        sla_hours=48,
        policy_notes=(
            "Direct deposit changes require identity verification and take up to two pay cycles "
            "to take effect; the current account stays active until then.",
            "Legal name changes require supporting documentation.",
        ),
    ),
    WorkflowDef(
        id="hr.pto_balance_correction",
        domain="hr",
        label="PTO balance correction",
        description="Correct a vacation, sick, or personal time balance that looks wrong.",
        fields=(
            FieldDef(
                "balance_type",
                "Which balance is wrong",
                type="enum",
                choices=("vacation", "sick", "personal"),
            ),
            FieldDef("expected_hours", "Balance the employee expected", type="number"),
            FieldDef("shown_hours", "Balance currently shown in the system", type="number"),
            FieldDef("explanation", "Why the expected balance is correct", type="text"),
        ),
        queue="HR Operations",
        approver_role="Manager",
        system="hris",
        sla_hours=48,
    ),
    WorkflowDef(
        id="hr.job_data_change",
        domain="hr",
        label="Job data change",
        description="Change title, department, manager, work location, or employment type.",
        fields=(
            FieldDef(
                "change_type",
                "What is changing",
                type="enum",
                choices=("title", "department", "manager", "work location", "employment type"),
            ),
            FieldDef("new_value", "The new value"),
            FieldDef("effective_date", "When the change takes effect", type="date"),
            FieldDef("business_reason", "Business reason for the change", type="text"),
        ),
        queue="HR Operations",
        approver_role="HR Business Partner",
        system="hris",
        sla_hours=72,
    ),
    # ----------------------------------------------------------------- time
    WorkflowDef(
        id="time.missed_punch",
        domain="time",
        label="Missed punch correction",
        description="Add a clock-in, clock-out, or meal punch that was never recorded.",
        fields=(
            _WORK_DATE,
            FieldDef(
                "punch_type",
                "Which punch is missing",
                type="enum",
                choices=("clock in", "clock out", "meal start", "meal end"),
            ),
            FieldDef("correct_time", "The time the punch should show (HH:MM)", type="time", example="17:30"),
            _REASON,
        ),
        queue="Timekeeping",
        approver_role="Manager",
        system="timekeeping",
        sla_hours=24,
        policy_notes=(
            f"Corrections older than {PAY_PERIOD_LOCK_DAYS} days fall in a closed pay period and are "
            "routed to Payroll for an off-cycle adjustment.",
        ),
    ),
    WorkflowDef(
        id="time.shift_correction",
        domain="time",
        label="Shift hours correction",
        description="Correct the total hours recorded for a shift that was already worked.",
        fields=(
            _WORK_DATE,
            FieldDef("recorded_hours", "Hours currently showing", type="number"),
            FieldDef("correct_hours", "Hours actually worked", type="number"),
            _REASON,
        ),
        queue="Timekeeping",
        approver_role="Manager",
        system="timekeeping",
        sla_hours=24,
        policy_notes=(
            f"Corrections older than {PAY_PERIOD_LOCK_DAYS} days fall in a closed pay period and are "
            "routed to Payroll for an off-cycle adjustment.",
        ),
    ),
    WorkflowDef(
        id="time.overtime_approval",
        domain="time",
        label="Overtime approval",
        description="Get overtime approved before or after it is worked.",
        fields=(
            _WORK_DATE,
            FieldDef("estimated_hours", "Overtime hours expected or worked", type="number"),
            FieldDef("reason", "Why the overtime is needed", type="text"),
            FieldDef("coverage_plan", "How the rest of the schedule is covered", type="text", required=False),
        ),
        queue="Timekeeping",
        approver_role="Manager",
        system="timekeeping",
        sla_hours=8,
        policy_notes=(
            "More than 12 overtime hours in a single day requires Site Director approval.",
        ),
    ),
    WorkflowDef(
        id="time.schedule_change",
        domain="time",
        label="Schedule change request",
        description="Request a shift swap, availability change, or schedule adjustment.",
        fields=(
            FieldDef("affected_dates", "Dates the change applies to", example="2026-08-20 to 2026-08-22"),
            FieldDef("requested_change", "What should change", type="text"),
            FieldDef("reason", "Why the change is needed", type="text"),
            FieldDef("coverage_arranged_with", "Coworker covering, if any", required=False),
        ),
        queue="Workforce Scheduling",
        approver_role="Manager",
        system="timekeeping",
        sla_hours=48,
    ),
)

BY_ID: dict[str, WorkflowDef] = {w.id: w for w in WORKFLOWS}


# --------------------------------------------------------------------------
# Policy checks
# --------------------------------------------------------------------------


def _check_retroactive_time(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    """Shared rule for time corrections tied to a single work date."""
    findings: list[Finding] = []
    work_date = _as_date(fields.get("work_date"))
    if work_date is None:
        return findings
    if work_date > ctx.today:
        findings.append(
            Finding(
                "block",
                f"work_date {work_date.isoformat()} is in the future. A correction can only be "
                "filed for a shift that has already happened.",
            )
        )
        return findings
    age = (ctx.today - work_date).days
    if age > PAY_PERIOD_LOCK_DAYS:
        findings.append(
            Finding(
                "approval",
                f"work_date is {age} days old, past the {PAY_PERIOD_LOCK_DAYS}-day pay period lock. "
                "This becomes an off-cycle payroll adjustment rather than a timecard edit.",
                route_to="Payroll Manager",
                queue="HR Payroll",
            )
        )
    return findings


def _check_discount(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    findings: list[Finding] = []
    pct = _as_float(fields.get("discount_percent"))
    if pct is None:
        return findings
    if pct <= 0:
        findings.append(Finding("block", "discount_percent must be greater than zero."))
        return findings
    if pct > MAX_DISCOUNT_PERCENT:
        findings.append(
            Finding(
                "block",
                f"{pct:g}% exceeds the {MAX_DISCOUNT_PERCENT:g}% maximum authorized discount. "
                "A deal at this price needs an executive exception filed outside this system.",
            )
        )
        return findings
    for threshold, approver in DISCOUNT_LADDER:
        if pct > threshold:
            findings.append(
                Finding(
                    "approval",
                    f"{pct:g}% is above the {threshold:g}% threshold, so it needs {approver} sign-off.",
                    route_to=approver,
                )
            )
            break
    return findings


def _check_access(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    findings: list[Finding] = []
    system_name = str(fields.get("system_name") or "").strip().lower()
    if any(restricted in system_name for restricted in RESTRICTED_SYSTEMS):
        findings.append(
            Finding(
                "approval",
                f"'{fields.get('system_name')}' is a restricted system, so a security review is "
                "required on top of manager approval.",
                route_to="Security Review Board",
            )
        )
    if str(fields.get("access_level") or "").strip().lower() == "admin":
        findings.append(
            Finding(
                "approval",
                "Admin-level access always requires a security review.",
                route_to="Security Review Board",
            )
        )
    if str(fields.get("duration") or "").strip().lower() == "temporary" and not fields.get("end_date"):
        findings.append(
            Finding("block", "Temporary access requires an end_date. Ask when the access should expire.")
        )
    end_date = _as_date(fields.get("end_date"))
    if end_date and end_date <= ctx.today:
        findings.append(Finding("block", "end_date must be in the future."))
    return findings


def _check_incident(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    impact = str(fields.get("impact") or "").strip().lower()
    if impact in {"whole site", "customers"}:
        return [
            Finding(
                "note",
                f"Impact '{impact}' makes this a priority 1 incident — the service desk is paged "
                "immediately rather than working it in queue order.",
                queue="IT Major Incident",
            )
        ]
    return []


def _check_payroll_correction(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    findings: list[Finding] = []
    period_end = _as_date(fields.get("pay_period_end"))
    if period_end and period_end > ctx.today:
        findings.append(
            Finding(
                "block",
                f"pay_period_end {period_end.isoformat()} is in the future. Corrections can only be "
                "filed against a pay period that has already been paid.",
            )
        )
    expected = _as_float(fields.get("expected_amount"))
    received = _as_float(fields.get("received_amount"))
    if expected is not None and received is not None:
        delta = expected - received
        if delta <= 0:
            findings.append(
                Finding(
                    "note",
                    "expected_amount is not greater than received_amount — confirm the direction of "
                    "the discrepancy before filing.",
                )
            )
        elif delta > 1000:
            findings.append(
                Finding(
                    "approval",
                    f"The ${delta:,.2f} shortfall is over the $1,000 threshold, so the Payroll "
                    "Director must approve an off-cycle payment.",
                    route_to="Payroll Director",
                )
            )
    return findings


def _check_personal_info(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    findings: list[Finding] = []
    target = str(fields.get("field_to_update") or "").strip().lower()
    if target == "direct deposit":
        findings.append(
            Finding(
                "approval",
                "Direct deposit changes require identity verification before they take effect, and "
                "can take up to two pay cycles. The existing account keeps receiving pay until then.",
                route_to="Payroll Verification",
            )
        )
    if target == "legal name":
        findings.append(
            Finding("note", "A legal name change needs supporting documentation attached in the HRIS.")
        )
    return findings


def _check_job_data(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    effective = _as_date(fields.get("effective_date"))
    if effective and effective < ctx.today:
        return [
            Finding(
                "note",
                f"effective_date {effective.isoformat()} is retroactive, which may trigger a "
                "retroactive pay calculation.",
            )
        ]
    return []


def _check_overtime(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    findings: list[Finding] = []
    hours = _as_float(fields.get("estimated_hours"))
    if hours is not None:
        if hours <= 0:
            findings.append(Finding("block", "estimated_hours must be greater than zero."))
        elif hours > 12:
            findings.append(
                Finding(
                    "approval",
                    f"{hours:g} overtime hours in one day is above the 12-hour threshold and needs "
                    "Site Director approval.",
                    route_to="Site Director",
                )
            )
    work_date = _as_date(fields.get("work_date"))
    if work_date and work_date < ctx.today:
        findings.append(
            Finding("note", "This overtime was already worked, so the manager is attesting to it after the fact.")
        )
    return findings


def _check_pto(fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    expected = _as_float(fields.get("expected_hours"))
    shown = _as_float(fields.get("shown_hours"))
    if expected is not None and shown is not None and expected <= shown:
        return [
            Finding(
                "note",
                "expected_hours is not greater than shown_hours — confirm which direction the "
                "balance is wrong before filing.",
            )
        ]
    return []


POLICY_CHECKS: dict[str, PolicyCheck] = {
    "sales.discount_approval": _check_discount,
    "it.access_request": _check_access,
    "it.incident": _check_incident,
    "hr.payroll_correction": _check_payroll_correction,
    "hr.personal_info_update": _check_personal_info,
    "hr.job_data_change": _check_job_data,
    "hr.pto_balance_correction": _check_pto,
    "time.missed_punch": _check_retroactive_time,
    "time.shift_correction": _check_retroactive_time,
    "time.overtime_approval": _check_overtime,
}


# --------------------------------------------------------------------------
# Public helpers
# --------------------------------------------------------------------------


def get(workflow_id: str) -> WorkflowDef | None:
    return BY_ID.get(workflow_id.strip())


def list_workflows(domain: str | None = None) -> list[WorkflowDef]:
    if not domain:
        return list(WORKFLOWS)
    key = domain.strip().lower()
    return [w for w in WORKFLOWS if w.domain == key]


def missing_required(workflow: WorkflowDef, fields: dict[str, Any]) -> list[str]:
    """Required field names that are absent, empty, or whitespace-only."""
    missing = []
    for f in workflow.required_fields:
        value = fields.get(f.name)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(f.name)
    return missing


def invalid_choices(workflow: WorkflowDef, fields: dict[str, Any]) -> list[str]:
    """Human-readable messages for enum fields set to a value outside their choices."""
    problems = []
    for f in workflow.fields:
        if f.type != "enum" or not f.choices:
            continue
        value = fields.get(f.name)
        if value is None or (isinstance(value, str) and not value.strip()):
            continue
        if str(value).strip().lower() not in {c.lower() for c in f.choices}:
            problems.append(f"{f.name}='{value}' is not one of: {', '.join(f.choices)}")
    return problems


def evaluate_policy(workflow: WorkflowDef, fields: dict[str, Any], ctx: PolicyContext) -> list[Finding]:
    """Run structural validation plus the workflow's registered policy check."""
    findings: list[Finding] = [
        Finding("block", f"Missing required field: {name}") for name in missing_required(workflow, fields)
    ]
    findings += [Finding("block", msg) for msg in invalid_choices(workflow, fields)]
    check = POLICY_CHECKS.get(workflow.id)
    if check:
        findings += check(fields, ctx)
    return findings


def effective_approver(workflow: WorkflowDef, findings: list[Finding]) -> str | None:
    """The approver a request routes to once policy findings are applied.

    An ``approval`` finding naming a `route_to` overrides the workflow default;
    the last one wins, so the most specific escalation registered by a check takes
    effect.
    """
    approver = workflow.approver_role
    for finding in findings:
        if finding.level == "approval" and finding.route_to:
            approver = finding.route_to
    return approver


def effective_queue(workflow: WorkflowDef, findings: list[Finding]) -> str:
    """The queue a request lands in once policy findings are applied.

    Any finding may re-queue a request — a priority-1 incident is re-queued by a
    ``note``, not an approval — so every level is considered here.
    """
    queue = workflow.queue
    for finding in findings:
        if finding.queue:
            queue = finding.queue
    return queue


def blocking(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.level == "block"]

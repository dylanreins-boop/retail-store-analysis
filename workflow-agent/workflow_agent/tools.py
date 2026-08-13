"""Tools the agent calls, bound to a `WorkflowServices` container.

Every tool returns a JSON string. Errors are returned as `{"error": ...}` rather
than raised, so a bad argument becomes something the model can correct on the next
turn instead of killing the run.
"""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from anthropic import beta_tool

from . import catalog
from .models import Finding
from .services import WorkflowServices
from .store import build_request

MAX_LOOKUP_RESULTS = 10


def _json(payload: Any) -> str:
    return json.dumps(payload, indent=2, default=str)


def _error(message: str, **extra: Any) -> str:
    return _json({"error": message, **extra})


def _parse_fields(fields_json: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse the agent-supplied field object. Returns (fields, error_message)."""
    if not fields_json or not fields_json.strip():
        return {}, None
    try:
        parsed = json.loads(fields_json)
    except json.JSONDecodeError as exc:
        return None, f"fields_json is not valid JSON ({exc.msg} at position {exc.pos})."
    if not isinstance(parsed, dict):
        return None, "fields_json must be a JSON object mapping field names to values."
    return parsed, None


def _parse_date_arg(value: str, label: str) -> tuple[date | None, str | None]:
    try:
        return date.fromisoformat(value.strip()[:10]), None
    except (ValueError, AttributeError):
        return None, f"{label} must be an ISO date like 2026-08-13."


def build_tools(services: WorkflowServices) -> list[Any]:
    """Create the tool set for one session, closed over its service container."""

    @beta_tool
    def list_workflows(domain: str = "") -> str:
        """List the request types this company supports.

        Call this when you are not yet sure which workflow a request maps to.

        Args:
            domain: Optional filter — one of "sales", "it", "hr", or "time".
                Leave empty to list everything.
        """
        if domain and domain.strip().lower() not in catalog.DOMAINS:
            return _error(
                f"Unknown domain '{domain}'.", valid_domains=sorted(catalog.DOMAINS)
            )
        workflows = catalog.list_workflows(domain or None)
        return _json(
            {
                "domains": catalog.DOMAINS,
                "workflows": [
                    {
                        "workflow_id": w.id,
                        "domain": w.domain,
                        "label": w.label,
                        "description": w.description,
                    }
                    for w in workflows
                ],
            }
        )

    @beta_tool
    def describe_workflow(workflow_id: str) -> str:
        """Get the full field list, routing, and policy notes for one workflow.

        Call this before asking the employee for details, so you ask for exactly the
        fields this workflow needs and nothing more.

        Args:
            workflow_id: The workflow identifier, e.g. "time.missed_punch".
        """
        workflow = catalog.get(workflow_id)
        if workflow is None:
            return _error(
                f"No workflow with id '{workflow_id}'.",
                known_ids=[w.id for w in catalog.WORKFLOWS],
            )
        return _json(workflow.to_dict())

    @beta_tool
    def whoami() -> str:
        """Get the signed-in employee's profile and their manager.

        Requests are always filed as this person. Use it to pre-fill things you would
        otherwise have to ask for, such as their work location or department.
        """
        employee = services.employee
        if employee is None:
            return _error(f"No employee record for '{services.employee_id}'.")
        manager = services.manager
        return _json(
            {
                "employee": employee.to_dict(),
                "manager": manager.to_dict() if manager else None,
                "today": services.today.isoformat(),
            }
        )

    @beta_tool
    def lookup_employee(query: str) -> str:
        """Look up coworkers by name, email, employee ID, title, or department.

        Use this to resolve a person the employee mentions by name, for example the
        coworker covering a shift or the current owner of an account.

        Args:
            query: Any part of a name, email, employee ID, title, or department.
        """
        matches = services.directory.find_employees(query)
        if not matches:
            return _json({"query": query, "matches": [], "note": "No employee matched."})
        return _json(
            {
                "query": query,
                "matches": [e.to_dict() for e in matches[:MAX_LOOKUP_RESULTS]],
                "truncated": len(matches) > MAX_LOOKUP_RESULTS,
            }
        )

    @beta_tool
    def get_time_punches(start_date: str, end_date: str) -> str:
        """Read the signed-in employee's timeclock punches for a date range.

        Use this for time corrections: it shows what the clock actually recorded, so
        you can confirm which punch is missing or wrong instead of taking the
        employee's word for the date.

        Args:
            start_date: First date to include, ISO format (YYYY-MM-DD).
            end_date: Last date to include, ISO format (YYYY-MM-DD).
        """
        start, err = _parse_date_arg(start_date, "start_date")
        if err:
            return _error(err)
        end, err = _parse_date_arg(end_date, "end_date")
        if err:
            return _error(err)
        assert start is not None and end is not None
        if (end - start).days > 90:
            return _error("Date range is longer than 90 days. Narrow it down.")

        punches = services.timekeeping.get_punches(services.employee_id, start, end)
        period = services.timekeeping.get_pay_period(end)
        return _json(
            {
                "employee_id": services.employee_id,
                "range": {"start": start.isoformat(), "end": end.isoformat()},
                "punches": [p.to_dict() for p in punches],
                "missing_punches": [p.to_dict() for p in punches if p.recorded_at is None],
                "pay_period_for_end_date": period.to_dict() if period else None,
            }
        )

    @beta_tool
    def find_deals(query: str = "") -> str:
        """Look up CRM deals by ID, deal name, or account name.

        Use this for discount and commission requests to confirm the deal exists and
        to read its list price and current discount.

        Args:
            query: Deal ID, deal name, or account name. Leave empty to list the
                signed-in employee's own deals.
        """
        deals = (
            services.crm.find_deals(query)
            if query.strip()
            else services.crm.deals_for_owner(services.employee_id)
        )
        return _json({"query": query, "deals": [d.to_dict() for d in deals[:MAX_LOOKUP_RESULTS]]})

    @beta_tool
    def check_request(workflow_id: str, fields_json: str) -> str:
        """Dry-run a request: report missing fields and policy findings without filing it.

        Call this once you believe you have the fields, before submit_request. It
        tells you what is still missing, what would be blocked, and which approver the
        request would route to.

        Args:
            workflow_id: The workflow identifier, e.g. "sales.discount_approval".
            fields_json: JSON object mapping field names to values, e.g.
                '{"deal_id": "DEAL-4417", "discount_percent": 22}'.
        """
        workflow = catalog.get(workflow_id)
        if workflow is None:
            return _error(f"No workflow with id '{workflow_id}'.")
        fields, err = _parse_fields(fields_json)
        if err:
            return _error(err)
        assert fields is not None

        findings = catalog.evaluate_policy(workflow, fields, services.policy_context())
        blocks = catalog.blocking(findings)
        return _json(
            {
                "workflow_id": workflow.id,
                "ready_to_submit": not blocks,
                "missing_required_fields": catalog.missing_required(workflow, fields),
                "findings": [f.to_dict() for f in findings],
                "would_route_to_queue": catalog.effective_queue(workflow, findings),
                "would_require_approval_from": catalog.effective_approver(workflow, findings),
                "sla_hours": workflow.sla_hours,
            }
        )

    @beta_tool
    def submit_request(workflow_id: str, fields_json: str, summary: str) -> str:
        """File the request. This is the action the employee is here for.

        Only call this after check_request reports ready_to_submit, and after the
        employee has confirmed the details you collected. It is rejected if any field
        is missing or any policy rule blocks it.

        Args:
            workflow_id: The workflow identifier, e.g. "time.missed_punch".
            fields_json: JSON object mapping field names to values.
            summary: One sentence describing the request, written for the person who
                will work the queue.
        """
        workflow = catalog.get(workflow_id)
        if workflow is None:
            return _error(f"No workflow with id '{workflow_id}'.")
        fields, err = _parse_fields(fields_json)
        if err:
            return _error(err)
        assert fields is not None
        if not summary.strip():
            return _error("summary is required — describe the request in one sentence.")

        findings = catalog.evaluate_policy(workflow, fields, services.policy_context())
        blocks = catalog.blocking(findings)
        if blocks:
            return _json(
                {
                    "filed": False,
                    "reason": "Blocked by validation or policy. Resolve these, then submit again.",
                    "blocking_findings": [f.to_dict() for f in blocks],
                    "missing_required_fields": catalog.missing_required(workflow, fields),
                }
            )

        request = build_request(
            workflow_id=workflow.id,
            employee_id=services.employee_id,
            summary=summary.strip(),
            fields=fields,
            queue=catalog.effective_queue(workflow, findings),
            approver_role=catalog.effective_approver(workflow, findings),
            system=workflow.system,
            sla_hours=workflow.sla_hours,
            findings=findings,
        )
        filed = services.tickets.create(request)
        return _json({"filed": True, "request": filed.to_dict()})

    @beta_tool
    def list_my_requests() -> str:
        """List requests the signed-in employee has already filed.

        Use this to check whether a request already exists before filing a duplicate.
        """
        requests = services.tickets.list_for_employee(services.employee_id)
        return _json(
            {
                "employee_id": services.employee_id,
                "count": len(requests),
                "requests": [
                    {
                        "request_id": r.id,
                        "workflow_id": r.workflow_id,
                        "summary": r.summary,
                        "status": r.status,
                        "queue": r.queue,
                        "created_at": r.created_at.isoformat(timespec="seconds"),
                        "due_at": r.due_at.isoformat(timespec="seconds"),
                    }
                    for r in requests
                ],
            }
        )

    @beta_tool
    def get_request(request_id: str) -> str:
        """Get the full detail and status history of one filed request.

        Args:
            request_id: The request identifier, e.g. "REQ-TIME-0001".
        """
        request = services.tickets.get(request_id)
        if request is None:
            return _error(f"No request with id '{request_id}'.")
        payload: dict[str, Any] = {"request": request.to_dict()}
        events = getattr(services.tickets, "events", None)
        if callable(events):
            payload["history"] = events(request_id)
        return _json(payload)

    return [
        list_workflows,
        describe_workflow,
        whoami,
        lookup_employee,
        get_time_punches,
        find_deals,
        check_request,
        submit_request,
        list_my_requests,
        get_request,
    ]


__all__ = ["build_tools", "Finding"]

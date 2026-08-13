"""Core data types shared across the catalog, backends, and store."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Callable, Literal

FieldType = Literal["string", "text", "number", "date", "time", "enum", "boolean"]
FindingLevel = Literal["block", "approval", "note"]
RequestStatus = Literal["submitted", "pending_approval", "in_progress", "resolved", "rejected"]


@dataclass(frozen=True)
class FieldDef:
    """One piece of information a workflow needs before it can be filed."""

    name: str
    description: str
    type: FieldType = "string"
    required: bool = True
    choices: tuple[str, ...] = ()
    example: str = ""

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "name": self.name,
            "type": self.type,
            "required": self.required,
            "description": self.description,
        }
        if self.choices:
            out["choices"] = list(self.choices)
        if self.example:
            out["example"] = self.example
        return out


@dataclass(frozen=True)
class WorkflowDef:
    """A request type the agent knows how to intake and route."""

    id: str
    domain: str
    label: str
    description: str
    fields: tuple[FieldDef, ...]
    queue: str
    sla_hours: int
    system: str
    approver_role: str | None = None
    policy_notes: tuple[str, ...] = ()

    @property
    def required_fields(self) -> tuple[FieldDef, ...]:
        return tuple(f for f in self.fields if f.required)

    def field(self, name: str) -> FieldDef | None:
        return next((f for f in self.fields if f.name == name), None)

    def to_dict(self) -> dict[str, Any]:
        return {
            "workflow_id": self.id,
            "domain": self.domain,
            "label": self.label,
            "description": self.description,
            "fields": [f.to_dict() for f in self.fields],
            "routes_to_queue": self.queue,
            "approver_role": self.approver_role,
            "target_system": self.system,
            "sla_hours": self.sla_hours,
            "policy_notes": list(self.policy_notes),
        }


@dataclass(frozen=True)
class Finding:
    """The result of one policy rule firing against a set of field values.

    `route_to` names an approver that overrides the workflow default; `queue`
    overrides the queue the request lands in. Either may be set independently.
    """

    level: FindingLevel
    message: str
    route_to: str | None = None
    queue: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"level": self.level, "message": self.message}
        if self.route_to:
            out["route_to"] = self.route_to
        if self.queue:
            out["queue"] = self.queue
        return out


@dataclass(frozen=True)
class PolicyContext:
    """Everything a policy rule is allowed to know beyond the submitted fields."""

    today: date
    employee: Employee | None = None


PolicyCheck = Callable[[dict[str, Any], PolicyContext], list[Finding]]


@dataclass(frozen=True)
class Employee:
    id: str
    name: str
    email: str
    title: str
    department: str
    location: str
    manager_id: str | None = None
    roles: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "employee_id": self.id,
            "name": self.name,
            "email": self.email,
            "title": self.title,
            "department": self.department,
            "location": self.location,
            "manager_id": self.manager_id,
            "roles": list(self.roles),
        }


@dataclass(frozen=True)
class Punch:
    """A single timeclock event."""

    employee_id: str
    work_date: date
    punch_type: str
    recorded_at: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "work_date": self.work_date.isoformat(),
            "punch_type": self.punch_type,
            "recorded_at": self.recorded_at,
            "missing": self.recorded_at is None,
        }


@dataclass(frozen=True)
class PayPeriod:
    start: date
    end: date
    locked: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "start": self.start.isoformat(),
            "end": self.end.isoformat(),
            "locked": self.locked,
        }


@dataclass(frozen=True)
class Deal:
    id: str
    name: str
    account: str
    owner_id: str
    stage: str
    list_price: float
    proposed_price: float

    @property
    def discount_percent(self) -> float:
        if self.list_price <= 0:
            return 0.0
        return round((1 - self.proposed_price / self.list_price) * 100, 1)

    def to_dict(self) -> dict[str, Any]:
        return {
            "deal_id": self.id,
            "name": self.name,
            "account": self.account,
            "owner_id": self.owner_id,
            "stage": self.stage,
            "list_price": self.list_price,
            "proposed_price": self.proposed_price,
            "current_discount_percent": self.discount_percent,
        }


@dataclass
class Request:
    """A filed workflow request — the agent's output artifact."""

    id: str
    workflow_id: str
    employee_id: str
    summary: str
    fields: dict[str, Any]
    queue: str
    approver_role: str | None
    system: str
    status: RequestStatus
    created_at: datetime
    due_at: datetime
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "request_id": self.id,
            "workflow_id": self.workflow_id,
            "employee_id": self.employee_id,
            "summary": self.summary,
            "fields": self.fields,
            "routed_to_queue": self.queue,
            "approver_role": self.approver_role,
            "target_system": self.system,
            "status": self.status,
            "created_at": self.created_at.isoformat(timespec="seconds"),
            "due_at": self.due_at.isoformat(timespec="seconds"),
            "findings": [f.to_dict() for f in self.findings],
        }

"""Service container — the set of backends one agent session talks to."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from .backends.base import CRMBackend, DirectoryBackend, TicketingBackend, TimekeepingBackend
from .backends.mocks import MockCRM, MockDirectory, MockTimekeeping
from .models import Employee, PolicyContext
from .store import RequestStore


@dataclass
class WorkflowServices:
    """Everything a session needs, bound to one signed-in employee.

    `employee_id` is held here rather than passed as a tool argument on purpose:
    the agent can look other people up, but it can only file requests as the
    person actually using the app.
    """

    employee_id: str
    directory: DirectoryBackend
    timekeeping: TimekeepingBackend
    crm: CRMBackend
    tickets: TicketingBackend
    today: date = field(default_factory=date.today)

    @property
    def employee(self) -> Employee | None:
        return self.directory.get_employee(self.employee_id)

    @property
    def manager(self) -> Employee | None:
        return self.directory.get_manager(self.employee_id)

    def policy_context(self) -> PolicyContext:
        return PolicyContext(today=self.today, employee=self.employee)


def build_services(
    employee_id: str = "E1001",
    db_path: str | Path = ":memory:",
    today: date | None = None,
    store: RequestStore | None = None,
) -> WorkflowServices:
    """Wire up the default (all-mock) service container."""
    resolved_today = today or date.today()
    return WorkflowServices(
        employee_id=employee_id,
        directory=MockDirectory(),
        timekeeping=MockTimekeeping(today=resolved_today),
        crm=MockCRM(),
        tickets=store or RequestStore(db_path),
        today=resolved_today,
    )

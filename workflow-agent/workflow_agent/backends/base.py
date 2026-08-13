"""Backend interfaces.

Every system the agent touches sits behind one of these protocols. The mock
implementations in this package are what run today; a real Workday / ServiceNow /
Salesforce adapter satisfies the same protocol and drops in without the agent,
catalog, or UI changing.
"""

from __future__ import annotations

from datetime import date
from typing import Protocol, runtime_checkable

from ..models import Deal, Employee, PayPeriod, Punch, Request


@runtime_checkable
class DirectoryBackend(Protocol):
    """Employee directory — who someone is, and who approves their requests."""

    def get_employee(self, employee_id: str) -> Employee | None: ...

    def find_employees(self, query: str) -> list[Employee]: ...

    def get_manager(self, employee_id: str) -> Employee | None: ...

    def all_employees(self) -> list[Employee]: ...


@runtime_checkable
class TimekeepingBackend(Protocol):
    """Timeclock system — punches and pay period state."""

    def get_punches(self, employee_id: str, start: date, end: date) -> list[Punch]: ...

    def get_pay_period(self, on: date) -> PayPeriod | None: ...


@runtime_checkable
class CRMBackend(Protocol):
    """Sales system — deals available for discount and commission requests."""

    def get_deal(self, deal_id: str) -> Deal | None: ...

    def find_deals(self, query: str) -> list[Deal]: ...

    def deals_for_owner(self, employee_id: str) -> list[Deal]: ...


@runtime_checkable
class TicketingBackend(Protocol):
    """Wherever filed requests land — a service desk, an HRIS case queue, or both."""

    def create(self, request: Request) -> Request: ...

    def get(self, request_id: str) -> Request | None: ...

    def list_for_employee(self, employee_id: str, limit: int = 25) -> list[Request]: ...

    def list_all(self, limit: int = 100) -> list[Request]: ...

    def advance(self, request_id: str, status: str, note: str) -> Request | None: ...

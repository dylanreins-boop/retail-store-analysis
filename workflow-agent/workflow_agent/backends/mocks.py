"""In-memory mock implementations of the directory, timekeeping, and CRM backends.

The data is deliberately small and hand-written so demo conversations are
reproducible. Swap any one of these for a real adapter without touching the agent.
"""

from __future__ import annotations

from datetime import date, timedelta

from ..models import Deal, Employee, PayPeriod, Punch

EMPLOYEES: tuple[Employee, ...] = (
    Employee(
        id="E1001",
        name="Dana Whitfield",
        email="dana.whitfield@example.com",
        title="Store Associate",
        department="Retail Operations",
        location="Phoenix — Store 118",
        manager_id="E1002",
        roles=("employee",),
    ),
    Employee(
        id="E1002",
        name="Marcus Hale",
        email="marcus.hale@example.com",
        title="Store Manager",
        department="Retail Operations",
        location="Phoenix — Store 118",
        manager_id="E1003",
        roles=("employee", "manager"),
    ),
    Employee(
        id="E1003",
        name="Priya Raman",
        email="priya.raman@example.com",
        title="District Director",
        department="Retail Operations",
        location="Phoenix — District Office",
        manager_id=None,
        roles=("employee", "manager", "site director"),
    ),
    Employee(
        id="E2001",
        name="Toby Okafor",
        email="toby.okafor@example.com",
        title="Account Executive",
        department="Sales",
        location="Remote — AZ",
        manager_id="E2002",
        roles=("employee", "sales"),
    ),
    Employee(
        id="E2002",
        name="Lena Ortiz",
        email="lena.ortiz@example.com",
        title="Sales Manager",
        department="Sales",
        location="Phoenix — HQ",
        manager_id=None,
        roles=("employee", "manager", "sales manager"),
    ),
    Employee(
        id="E3001",
        name="Sam Beckett",
        email="sam.beckett@example.com",
        title="Payroll Specialist",
        department="Human Resources",
        location="Phoenix — HQ",
        manager_id="E1003",
        roles=("employee", "hr"),
    ),
)


class MockDirectory:
    """Directory backend backed by the fixed `EMPLOYEES` roster."""

    def __init__(self, employees: tuple[Employee, ...] = EMPLOYEES) -> None:
        self._by_id = {e.id: e for e in employees}

    def get_employee(self, employee_id: str) -> Employee | None:
        return self._by_id.get(employee_id.strip().upper())

    def find_employees(self, query: str) -> list[Employee]:
        q = query.strip().lower()
        if not q:
            return []
        return [
            e
            for e in self._by_id.values()
            if q in e.name.lower()
            or q in e.email.lower()
            or q == e.id.lower()
            or q in e.title.lower()
            or q in e.department.lower()
        ]

    def get_manager(self, employee_id: str) -> Employee | None:
        employee = self.get_employee(employee_id)
        if employee is None or employee.manager_id is None:
            return None
        return self.get_employee(employee.manager_id)

    def all_employees(self) -> list[Employee]:
        return list(self._by_id.values())


class MockTimekeeping:
    """Timeclock backend that generates a plausible punch history.

    Weekdays get a full four-punch day. To give the agent something real to find,
    one recent shift is missing its clock-out.
    """

    def __init__(self, today: date | None = None, missing_punch_offset_days: int = 2) -> None:
        self._today = today or date.today()
        self._missing_offset = missing_punch_offset_days

    def _missing_date(self) -> date:
        """The most recent weekday at least `_missing_offset` days back."""
        day = self._today - timedelta(days=self._missing_offset)
        while day.weekday() >= 5:  # skip Sat/Sun
            day -= timedelta(days=1)
        return day

    def get_punches(self, employee_id: str, start: date, end: date) -> list[Punch]:
        if start > end:
            start, end = end, start
        missing_on = self._missing_date()
        punches: list[Punch] = []
        day = start
        while day <= end:
            if day.weekday() < 5 and day <= self._today:
                schedule = [
                    ("clock in", "08:58"),
                    ("meal start", "12:31"),
                    ("meal end", "13:02"),
                    ("clock out", "17:04"),
                ]
                for punch_type, at in schedule:
                    recorded: str | None = at
                    if day == missing_on and punch_type == "clock out":
                        recorded = None
                    punches.append(Punch(employee_id, day, punch_type, recorded))
            day += timedelta(days=1)
        return punches

    def get_pay_period(self, on: date) -> PayPeriod | None:
        """Semi-monthly periods: the 1st–15th and the 16th–end of month."""
        if on.day <= 15:
            start = on.replace(day=1)
            end = on.replace(day=15)
        else:
            start = on.replace(day=16)
            next_month = (on.replace(day=28) + timedelta(days=4)).replace(day=1)
            end = next_month - timedelta(days=1)
        # A period is locked once it has fully elapsed.
        return PayPeriod(start=start, end=end, locked=end < self._today)


DEALS: tuple[Deal, ...] = (
    Deal("DEAL-4417", "Northwind renewal", "Northwind Retail", "E2001", "Negotiation", 120_000, 96_000),
    Deal("DEAL-4502", "Cascade expansion", "Cascade Grocers", "E2001", "Proposal", 45_000, 42_750),
    Deal("DEAL-4610", "Kestrel pilot", "Kestrel Foods", "E2002", "Discovery", 18_000, 18_000),
)


class MockCRM:
    """CRM backend backed by the fixed `DEALS` list."""

    def __init__(self, deals: tuple[Deal, ...] = DEALS) -> None:
        self._by_id = {d.id: d for d in deals}

    def get_deal(self, deal_id: str) -> Deal | None:
        return self._by_id.get(deal_id.strip().upper())

    def find_deals(self, query: str) -> list[Deal]:
        q = query.strip().lower()
        if not q:
            return []
        direct = self.get_deal(query)
        if direct:
            return [direct]
        return [d for d in self._by_id.values() if q in d.name.lower() or q in d.account.lower()]

    def deals_for_owner(self, employee_id: str) -> list[Deal]:
        owner = employee_id.strip().upper()
        return [d for d in self._by_id.values() if d.owner_id == owner]

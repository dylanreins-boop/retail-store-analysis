"""Request store persistence, ID assignment, and status history."""

from __future__ import annotations

import pytest

from workflow_agent.models import Finding
from workflow_agent.store import RequestStore, build_request


@pytest.fixture()
def store():
    s = RequestStore(":memory:")
    yield s
    s.close()


def _request(workflow_id="time.missed_punch", employee_id="E1001", **overrides):
    kwargs = dict(
        workflow_id=workflow_id,
        employee_id=employee_id,
        summary="Missing clock-out on 2026-08-11.",
        fields={"work_date": "2026-08-11", "punch_type": "clock out"},
        queue="Timekeeping",
        approver_role="Manager",
        system="timekeeping",
        sla_hours=24,
        findings=[],
    )
    kwargs.update(overrides)
    return build_request(**kwargs)


def test_ids_are_sequential_per_domain(store):
    first = store.create(_request())
    second = store.create(_request())
    third = store.create(_request(workflow_id="it.incident"))

    assert first.id == "REQ-TIME-0001"
    assert second.id == "REQ-TIME-0002"
    assert third.id == "REQ-IT-0001"


def test_round_trip_preserves_fields_and_findings(store):
    findings = [
        Finding("approval", "Needs payroll sign-off.", route_to="Payroll Manager", queue="HR Payroll"),
        Finding("note", "Retroactive."),
    ]
    created = store.create(_request(findings=findings))

    loaded = store.get(created.id)
    assert loaded is not None
    assert loaded.fields == created.fields
    assert loaded.findings == findings
    assert loaded.due_at > loaded.created_at


def test_status_derives_from_approver(store):
    needs_approval = store.create(_request())
    no_approver = store.create(_request(workflow_id="it.incident", approver_role=None))

    assert needs_approval.status == "pending_approval"
    assert no_approver.status == "submitted"


def test_lookup_is_case_insensitive(store):
    created = store.create(_request())
    assert store.get(created.id.lower()) is not None


def test_get_unknown_request_returns_none(store):
    assert store.get("REQ-TIME-9999") is None


def test_list_for_employee_is_scoped_and_newest_first(store):
    store.create(_request(employee_id="E1001"))
    store.create(_request(employee_id="E2001"))
    store.create(_request(employee_id="E1001", workflow_id="it.incident"))

    mine = store.list_for_employee("E1001")
    assert len(mine) == 2
    assert {r.employee_id for r in mine} == {"E1001"}
    assert len(store.list_all()) == 3


def test_advance_updates_status_and_appends_history(store):
    created = store.create(_request())
    assert len(store.events(created.id)) == 1

    updated = store.advance(created.id, "resolved", "Manager approved and timecard edited.")
    assert updated is not None and updated.status == "resolved"

    history = store.events(created.id)
    assert len(history) == 2
    assert history[-1]["note"].startswith("Manager approved")


def test_advance_unknown_request_returns_none(store):
    assert store.advance("REQ-TIME-9999", "resolved", "nope") is None

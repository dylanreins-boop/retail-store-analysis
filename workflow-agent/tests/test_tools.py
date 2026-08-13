"""Tool behavior, exercised directly — no model call and no API key required."""

from __future__ import annotations

import json
from datetime import date, timedelta

import pytest

from workflow_agent.services import build_services
from workflow_agent.store import RequestStore
from workflow_agent.tools import build_tools

TODAY = date(2026, 8, 13)


def _tools_for(employee_id: str):
    store = RequestStore(":memory:")
    services = build_services(employee_id=employee_id, today=TODAY, store=store)
    return {tool.name: tool for tool in build_tools(services)}, store


@pytest.fixture()
def tools():
    """Signed in as Dana Whitfield (E1001), a retail associate."""
    tool_map, store = _tools_for("E1001")
    yield tool_map
    store.close()


@pytest.fixture()
def sales_tools():
    """Signed in as Toby Okafor (E2001), an account executive who owns deals."""
    tool_map, store = _tools_for("E2001")
    yield tool_map
    store.close()


def call(tools, name, **kwargs):
    return json.loads(tools[name].call(kwargs))


# ---------------------------------------------------------------- discovery


def test_tool_set_is_stable(tools):
    assert set(tools) == {
        "list_workflows",
        "describe_workflow",
        "whoami",
        "lookup_employee",
        "get_time_punches",
        "find_deals",
        "check_request",
        "submit_request",
        "list_my_requests",
        "get_request",
    }


def test_every_tool_has_a_description(tools):
    for tool in tools.values():
        assert tool.description and len(tool.description) > 40, tool.name


def test_list_workflows_filters_by_domain(tools):
    everything = call(tools, "list_workflows")
    time_only = call(tools, "list_workflows", domain="time")

    assert len(time_only["workflows"]) < len(everything["workflows"])
    assert {w["domain"] for w in time_only["workflows"]} == {"time"}


def test_list_workflows_rejects_unknown_domain(tools):
    result = call(tools, "list_workflows", domain="marketing")
    assert "error" in result and "valid_domains" in result


def test_describe_workflow_returns_fields(tools):
    result = call(tools, "describe_workflow", workflow_id="time.missed_punch")
    assert result["routes_to_queue"] == "Timekeeping"
    assert {f["name"] for f in result["fields"]} == {
        "work_date",
        "punch_type",
        "correct_time",
        "reason",
    }


def test_describe_unknown_workflow_lists_known_ids(tools):
    result = call(tools, "describe_workflow", workflow_id="time.nope")
    assert "error" in result and result["known_ids"]


# ------------------------------------------------------------------ context


def test_whoami_includes_manager(tools):
    result = call(tools, "whoami")
    assert result["employee"]["employee_id"] == "E1001"
    assert result["manager"]["name"] == "Marcus Hale"
    assert result["today"] == TODAY.isoformat()


def test_lookup_employee_matches_partial_name(tools):
    result = call(tools, "lookup_employee", query="ortiz")
    assert [e["name"] for e in result["matches"]] == ["Lena Ortiz"]


def test_lookup_employee_handles_no_match(tools):
    assert call(tools, "lookup_employee", query="zzzz")["matches"] == []


def test_get_time_punches_surfaces_the_missing_punch(tools):
    result = call(
        tools,
        "get_time_punches",
        start_date=(TODAY - timedelta(days=7)).isoformat(),
        end_date=TODAY.isoformat(),
    )
    assert result["punches"]
    assert len(result["missing_punches"]) == 1
    assert result["missing_punches"][0]["punch_type"] == "clock out"


def test_get_time_punches_rejects_bad_dates(tools):
    result = call(tools, "get_time_punches", start_date="last tuesday", end_date="2026-08-13")
    assert "error" in result


def test_find_deals_defaults_to_own_deals(sales_tools):
    mine = call(sales_tools, "find_deals")
    assert {d["deal_id"] for d in mine["deals"]} == {"DEAL-4417", "DEAL-4502"}


def test_find_deals_by_account_name(tools):
    """Deal lookup by name works for anyone, not just the deal's owner."""
    result = call(tools, "find_deals", query="Northwind")
    assert result["deals"][0]["deal_id"] == "DEAL-4417"
    assert result["deals"][0]["current_discount_percent"] == 20.0


def test_find_deals_returns_nothing_for_a_non_owner(tools):
    assert call(tools, "find_deals")["deals"] == []


# -------------------------------------------------------------- check/submit


def test_check_request_reports_missing_fields(tools):
    result = call(
        tools,
        "check_request",
        workflow_id="time.missed_punch",
        fields_json=json.dumps({"work_date": (TODAY - timedelta(days=2)).isoformat()}),
    )
    assert result["ready_to_submit"] is False
    assert set(result["missing_required_fields"]) == {"punch_type", "correct_time", "reason"}


def test_check_request_reports_escalation_without_filing(tools):
    fields = {
        "work_date": (TODAY - timedelta(days=60)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Forgot to punch.",
    }
    result = call(
        tools, "check_request", workflow_id="time.missed_punch", fields_json=json.dumps(fields)
    )
    assert result["ready_to_submit"] is True
    assert result["would_route_to_queue"] == "HR Payroll"
    assert call(tools, "list_my_requests")["count"] == 0


def test_check_request_rejects_malformed_json(tools):
    result = call(tools, "check_request", workflow_id="time.missed_punch", fields_json="{not json")
    assert "not valid JSON" in result["error"]


def test_check_request_rejects_non_object_json(tools):
    result = call(tools, "check_request", workflow_id="time.missed_punch", fields_json="[1, 2]")
    assert "must be a JSON object" in result["error"]


def test_submit_refuses_incomplete_request(tools):
    result = call(
        tools,
        "submit_request",
        workflow_id="time.missed_punch",
        fields_json=json.dumps({"work_date": (TODAY - timedelta(days=2)).isoformat()}),
        summary="Missing punch.",
    )
    assert result["filed"] is False
    assert result["missing_required_fields"]
    assert call(tools, "list_my_requests")["count"] == 0


def test_submit_refuses_blocked_policy(tools):
    fields = {
        "work_date": (TODAY + timedelta(days=3)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Will forget to punch.",
    }
    result = call(
        tools,
        "submit_request",
        workflow_id="time.missed_punch",
        fields_json=json.dumps(fields),
        summary="Future punch.",
    )
    assert result["filed"] is False
    assert any("future" in f["message"] for f in result["blocking_findings"])


def test_submit_requires_a_summary(tools):
    fields = {
        "work_date": (TODAY - timedelta(days=2)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Forgot to punch.",
    }
    result = call(
        tools, "submit_request", workflow_id="time.missed_punch", fields_json=json.dumps(fields), summary="  "
    )
    assert "summary is required" in result["error"]


def test_submit_files_and_routes(tools):
    fields = {
        "work_date": (TODAY - timedelta(days=2)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Register line ran long past the end of shift.",
    }
    result = call(
        tools,
        "submit_request",
        workflow_id="time.missed_punch",
        fields_json=json.dumps(fields),
        summary="Add a 17:30 clock-out for 2026-08-11.",
    )
    assert result["filed"] is True

    request = result["request"]
    assert request["request_id"] == "REQ-TIME-0001"
    assert request["routed_to_queue"] == "Timekeeping"
    assert request["approver_role"] == "Manager"
    assert request["status"] == "pending_approval"
    assert request["employee_id"] == "E1001"

    listing = call(tools, "list_my_requests")
    assert listing["count"] == 1
    assert listing["requests"][0]["request_id"] == "REQ-TIME-0001"

    detail = call(tools, "get_request", request_id="REQ-TIME-0001")
    assert detail["request"]["fields"] == fields
    assert len(detail["history"]) == 1


def test_submit_files_against_the_signed_in_employee_only(tools):
    """The employee ID is bound to the session, so a spoofed field can't redirect it."""
    fields = {
        "work_date": (TODAY - timedelta(days=2)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Forgot to punch.",
        "employee_id": "E2001",
    }
    result = call(
        tools,
        "submit_request",
        workflow_id="time.missed_punch",
        fields_json=json.dumps(fields),
        summary="Add a clock-out.",
    )
    assert result["request"]["employee_id"] == "E1001"


def test_get_unknown_request_returns_error(tools):
    assert "error" in call(tools, "get_request", request_id="REQ-TIME-9999")

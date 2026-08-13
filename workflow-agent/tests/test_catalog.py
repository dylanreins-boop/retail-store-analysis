"""Catalog integrity and policy-rule behavior. No API key required."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from workflow_agent import catalog
from workflow_agent.models import Finding, PolicyContext

TODAY = date(2026, 8, 13)
CTX = PolicyContext(today=TODAY)


# ------------------------------------------------------------------ integrity


def test_workflow_ids_are_unique():
    ids = [w.id for w in catalog.WORKFLOWS]
    assert len(ids) == len(set(ids))


def test_every_workflow_is_well_formed():
    for workflow in catalog.WORKFLOWS:
        assert workflow.domain in catalog.DOMAINS, workflow.id
        assert workflow.id.startswith(f"{workflow.domain}."), workflow.id
        assert workflow.fields, workflow.id
        assert workflow.required_fields, f"{workflow.id} has no required fields"
        assert workflow.sla_hours > 0, workflow.id
        assert workflow.queue and workflow.system, workflow.id
        for field in workflow.fields:
            assert field.description, f"{workflow.id}.{field.name}"
            if field.type == "enum":
                assert field.choices, f"{workflow.id}.{field.name} is an enum with no choices"


def test_policy_checks_reference_real_workflows():
    for workflow_id in catalog.POLICY_CHECKS:
        assert workflow_id in catalog.BY_ID


def test_every_domain_has_at_least_one_workflow():
    for domain in catalog.DOMAINS:
        assert catalog.list_workflows(domain), domain


# ------------------------------------------------------------- field checking


def test_missing_required_ignores_optional_and_catches_blank():
    workflow = catalog.get("time.missed_punch")
    assert workflow is not None
    missing = catalog.missing_required(
        workflow, {"work_date": "2026-08-11", "punch_type": "clock out", "reason": "   "}
    )
    assert set(missing) == {"correct_time", "reason"}


def test_invalid_choices_flags_out_of_range_enum():
    workflow = catalog.get("time.missed_punch")
    assert workflow is not None
    problems = catalog.invalid_choices(workflow, {"punch_type": "lunch"})
    assert len(problems) == 1 and "punch_type" in problems[0]

    assert catalog.invalid_choices(workflow, {"punch_type": "Clock Out"}) == []


# ---------------------------------------------------------------- time policy


@pytest.mark.parametrize("workflow_id", ["time.missed_punch", "time.shift_correction"])
def test_future_work_date_is_blocked(workflow_id):
    workflow = catalog.get(workflow_id)
    assert workflow is not None
    findings = catalog.evaluate_policy(
        workflow, {"work_date": (TODAY + timedelta(days=1)).isoformat()}, CTX
    )
    assert any(f.level == "block" and "future" in f.message for f in findings)


def test_old_time_correction_escalates_to_payroll():
    workflow = catalog.get("time.missed_punch")
    assert workflow is not None
    fields = {
        "work_date": (TODAY - timedelta(days=45)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Register line ran long.",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert not catalog.blocking(findings)
    assert catalog.effective_queue(workflow, findings) == "HR Payroll"
    assert catalog.effective_approver(workflow, findings) == "Payroll Manager"


def test_recent_time_correction_uses_workflow_defaults():
    workflow = catalog.get("time.missed_punch")
    assert workflow is not None
    fields = {
        "work_date": (TODAY - timedelta(days=2)).isoformat(),
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Forgot to punch.",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert findings == []
    assert catalog.effective_queue(workflow, findings) == "Timekeeping"
    assert catalog.effective_approver(workflow, findings) == "Manager"


def test_excessive_overtime_needs_site_director():
    workflow = catalog.get("time.overtime_approval")
    assert workflow is not None
    fields = {
        "work_date": TODAY.isoformat(),
        "estimated_hours": 14,
        "reason": "Inventory count.",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert catalog.effective_approver(workflow, findings) == "Site Director"


# --------------------------------------------------------------- sales policy


@pytest.mark.parametrize(
    ("percent", "expected_approver"),
    [(10, "Sales Manager"), (22, "Sales Manager"), (30, "Sales Director"), (45, "VP Sales")],
)
def test_discount_ladder(percent, expected_approver):
    workflow = catalog.get("sales.discount_approval")
    assert workflow is not None
    fields = {"deal_id": "DEAL-4417", "discount_percent": percent, "justification": "Competitive bid."}
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert not catalog.blocking(findings)
    assert catalog.effective_approver(workflow, findings) == expected_approver


def test_discount_above_maximum_is_blocked():
    workflow = catalog.get("sales.discount_approval")
    assert workflow is not None
    fields = {"deal_id": "DEAL-4417", "discount_percent": "70%", "justification": "Big deal."}
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert any(f.level == "block" for f in findings)


# ------------------------------------------------------------------ it policy


def test_temporary_access_requires_end_date():
    workflow = catalog.get("it.access_request")
    assert workflow is not None
    fields = {
        "system_name": "Salesforce",
        "access_level": "write",
        "business_justification": "Update opportunities.",
        "duration": "temporary",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert any(f.level == "block" and "end_date" in f.message for f in findings)


def test_restricted_system_requires_security_review():
    workflow = catalog.get("it.access_request")
    assert workflow is not None
    fields = {
        "system_name": "Production Database (west)",
        "access_level": "read",
        "business_justification": "Debug a report.",
        "duration": "permanent",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert catalog.effective_approver(workflow, findings) == "Security Review Board"


def test_customer_impacting_incident_is_requeued():
    workflow = catalog.get("it.incident")
    assert workflow is not None
    fields = {
        "affected_system": "Point of Sale",
        "symptom_description": "Card reader rejects every card.",
        "started_at": "2026-08-13 09:15",
        "impact": "customers",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert not catalog.blocking(findings)
    assert catalog.effective_queue(workflow, findings) == "IT Major Incident"


# ------------------------------------------------------------------ hr policy


def test_large_payroll_shortfall_escalates():
    workflow = catalog.get("hr.payroll_correction")
    assert workflow is not None
    fields = {
        "pay_period_end": (TODAY - timedelta(days=5)).isoformat(),
        "issue_type": "missing hours",
        "expected_amount": 3200,
        "received_amount": 1500,
        "explanation": "Two weeks of overtime missing.",
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert catalog.effective_approver(workflow, findings) == "Payroll Director"


def test_direct_deposit_change_requires_verification():
    workflow = catalog.get("hr.personal_info_update")
    assert workflow is not None
    fields = {
        "field_to_update": "direct deposit",
        "new_value": "Routing 021000021 / Account 1234",
        "effective_date": TODAY.isoformat(),
    }
    findings = catalog.evaluate_policy(workflow, fields, CTX)
    assert catalog.effective_approver(workflow, findings) == "Payroll Verification"


# ------------------------------------------------------------------- routing


def test_last_approval_finding_wins():
    workflow = catalog.get("it.access_request")
    assert workflow is not None
    findings = [
        Finding("approval", "first", route_to="Manager"),
        Finding("approval", "second", route_to="Security Review Board"),
        Finding("note", "ignored for approver purposes", route_to="Nobody"),
    ]
    assert catalog.effective_approver(workflow, findings) == "Security Review Board"

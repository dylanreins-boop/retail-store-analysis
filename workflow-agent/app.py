"""Streamlit front end for the workflow intake agent.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import json
import os
from datetime import date

import streamlit as st

from workflow_agent import catalog
from workflow_agent.agent import DEFAULT_EFFORT, DEFAULT_MODEL, WorkflowAgent, api_key_present
from workflow_agent.backends.mocks import EMPLOYEES
from workflow_agent.services import build_services
from workflow_agent.store import RequestStore

DB_PATH = os.environ.get("WORKFLOW_AGENT_DB", "data/requests.db")
MODEL = os.environ.get("WORKFLOW_AGENT_MODEL", DEFAULT_MODEL)
EFFORT_LEVELS = ("low", "medium", "high", "xhigh")

EXAMPLE_PROMPTS = {
    "Time correction": "I forgot to clock out on Tuesday and my hours are short.",
    "IT access": "I need write access to Salesforce so I can update opportunity records.",
    "HR payroll": "My last paycheck was missing my shift differential — about $180 short.",
    "Sales discount": "I need 20% off list on the Northwind renewal to beat a competing bid.",
}

STATUS_COLORS = {
    "submitted": "🟦",
    "pending_approval": "🟨",
    "in_progress": "🟧",
    "resolved": "🟩",
    "rejected": "🟥",
}

st.set_page_config(page_title="Workflow Agent", page_icon="🧭", layout="wide")


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------


def get_store() -> RequestStore:
    if "store" not in st.session_state:
        st.session_state.store = RequestStore(DB_PATH)
    return st.session_state.store


def get_agent(employee_id: str, effort: str) -> WorkflowAgent:
    """Rebuild the agent when the signed-in employee or effort changes.

    The store is deliberately not rebuilt, so previously filed requests survive a
    switch between demo users.
    """
    signature = (employee_id, effort)
    if st.session_state.get("agent_signature") != signature:
        services = build_services(
            employee_id=employee_id,
            today=date.today(),
            store=get_store(),
        )
        st.session_state.agent = WorkflowAgent(services, model=MODEL, effort=effort)
        st.session_state.agent_signature = signature
        st.session_state.transcript = []
    return st.session_state.agent


st.session_state.setdefault("transcript", [])


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------

with st.sidebar:
    st.title("🧭 Workflow Agent")
    st.caption("Describe a problem in plain English. The agent finds the right request type, collects what it needs, and files it.")

    st.subheader("Signed in as")
    employee = st.selectbox(
        "Demo user",
        options=EMPLOYEES,
        format_func=lambda e: f"{e.name} — {e.title}",
        label_visibility="collapsed",
    )
    st.caption(f"{employee.id} · {employee.department} · {employee.location}")

    st.subheader("Model")
    st.caption(f"`{MODEL}`")
    effort = st.select_slider(
        "Reasoning effort",
        options=EFFORT_LEVELS,
        value=DEFAULT_EFFORT,
        help="Higher effort reasons more before acting, at higher latency and cost.",
    )

    if st.button("Reset conversation", width="stretch"):
        st.session_state.pop("agent_signature", None)
        st.session_state.transcript = []
        st.rerun()

    st.divider()
    st.caption(
        f"{len(catalog.WORKFLOWS)} workflows across {len(catalog.DOMAINS)} domains · "
        f"store: `{DB_PATH}`"
    )

agent = get_agent(employee.id, effort)


# --------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------

chat_tab, requests_tab, catalog_tab = st.tabs(["Assistant", "Filed requests", "Workflow catalog"])


with chat_tab:
    ready = api_key_present()
    if not ready:
        st.error(
            "No Anthropic credential found. Set `ANTHROPIC_API_KEY` in your environment "
            "(or a `.env` file — see `.env.example`) and restart the app. The Filed requests "
            "and Workflow catalog tabs work without one.",
            icon="🔑",
        )

    if not st.session_state.transcript:
        st.markdown("**Try one of these, or just describe your own problem:**")
        columns = st.columns(len(EXAMPLE_PROMPTS))
        for column, (label, prompt) in zip(columns, EXAMPLE_PROMPTS.items()):
            if column.button(label, width="stretch", disabled=not ready):
                st.session_state.queued_prompt = prompt
                st.rerun()

    for entry in st.session_state.transcript:
        with st.chat_message(entry["role"]):
            if entry.get("tool_calls"):
                with st.expander(f"🔧 {len(entry['tool_calls'])} tool call(s)", expanded=False):
                    for call in entry["tool_calls"]:
                        st.markdown(f"**`{call['name']}`**")
                        if call["input"]:
                            st.code(json.dumps(call["input"], indent=2), language="json")
                        st.code(call["result"][:4000], language="json")
            st.markdown(entry["content"])
            if entry.get("usage"):
                st.caption(entry["usage"])

    typed = st.chat_input("Describe what you need…", disabled=not ready)
    prompt = typed or st.session_state.pop("queued_prompt", None)

    if prompt:
        st.session_state.transcript.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Working…"):
                try:
                    turn = agent.send(prompt)
                except Exception as exc:  # surfaced in the UI rather than a stack trace
                    st.error(f"The agent call failed: {exc}")
                    st.session_state.transcript.append(
                        {"role": "assistant", "content": f"⚠️ The agent call failed: `{exc}`"}
                    )
                    st.stop()

            tool_calls = [{"name": c.name, "input": c.input, "result": c.result} for c in turn.tool_calls]
            usage = f"{turn.input_tokens:,} in / {turn.output_tokens:,} out tokens"
            st.session_state.transcript.append(
                {
                    "role": "assistant",
                    "content": turn.text or "_(no response text)_",
                    "tool_calls": tool_calls,
                    "usage": usage,
                }
            )
        st.rerun()


with requests_tab:
    header, refresh = st.columns([4, 1])
    header.subheader("Filed requests")
    if refresh.button("Refresh", width="stretch"):
        st.rerun()

    scope = st.radio(
        "Scope", ["Mine", "All users"], horizontal=True, label_visibility="collapsed"
    )
    requests = (
        get_store().list_for_employee(employee.id)
        if scope == "Mine"
        else get_store().list_all()
    )

    if not requests:
        st.info("Nothing filed yet. File something from the Assistant tab and it will show up here.")
    else:
        st.dataframe(
            [
                {
                    "Request": r.id,
                    "Status": f"{STATUS_COLORS.get(r.status, '⬜')} {r.status.replace('_', ' ')}",
                    "Workflow": r.workflow_id,
                    "Summary": r.summary,
                    "Queue": r.queue,
                    "Approver": r.approver_role or "—",
                    "Due": r.due_at.strftime("%Y-%m-%d %H:%M"),
                }
                for r in requests
            ],
            width="stretch",
            hide_index=True,
        )

        selected = st.selectbox(
            "Inspect a request", options=[r.id for r in requests], index=0
        )
        chosen = next((r for r in requests if r.id == selected), None)
        if chosen:
            detail, history = st.columns(2)
            with detail:
                st.markdown("**Submitted fields**")
                st.json(chosen.fields)
                if chosen.findings:
                    st.markdown("**Policy findings**")
                    for finding in chosen.findings:
                        icon = {"block": "🛑", "approval": "🔐", "note": "ℹ️"}.get(finding.level, "•")
                        st.markdown(f"{icon} {finding.message}")
            with history:
                st.markdown("**History**")
                for event in get_store().events(chosen.id):
                    st.markdown(f"`{event['at'][:19]}` — **{event['status']}** — {event['note']}")

                st.markdown("**Simulate the downstream system**")
                new_status = st.selectbox(
                    "New status",
                    ["in_progress", "resolved", "rejected"],
                    key=f"status-{chosen.id}",
                )
                note = st.text_input("Note", key=f"note-{chosen.id}", placeholder="Approved by manager")
                if st.button("Apply", key=f"apply-{chosen.id}"):
                    get_store().advance(chosen.id, new_status, note or f"Status set to {new_status}.")
                    st.rerun()


with catalog_tab:
    st.subheader("Workflow catalog")
    st.caption(
        "Everything the agent can file. Adding a workflow is a data change in "
        "`workflow_agent/catalog.py` — no agent or UI code changes."
    )
    domain_filter = st.selectbox(
        "Domain", options=["all", *catalog.DOMAINS], format_func=lambda d: d if d == "all" else catalog.DOMAINS[d]
    )
    for workflow in catalog.list_workflows(None if domain_filter == "all" else domain_filter):
        with st.expander(f"**{workflow.label}** · `{workflow.id}`"):
            st.markdown(workflow.description)
            st.markdown(
                f"Routes to **{workflow.queue}** · approver: **{workflow.approver_role or 'none'}** · "
                f"system: `{workflow.system}` · SLA: **{workflow.sla_hours}h**"
            )
            st.dataframe(
                [
                    {
                        "Field": f.name,
                        "Type": f.type,
                        "Required": "yes" if f.required else "no",
                        "Description": f.description,
                        "Choices": ", ".join(f.choices) if f.choices else "—",
                    }
                    for f in workflow.fields
                ],
                width="stretch",
                hide_index=True,
            )
            for note in workflow.policy_notes:
                st.caption(f"⚖️ {note}")

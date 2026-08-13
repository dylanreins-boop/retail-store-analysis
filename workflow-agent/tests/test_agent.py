"""Agent loop tests against a mocked Messages API transport.

These exercise the real tool runner and the real tools — only the HTTP layer is
faked — so tool execution, result pairing, and history mirroring are all covered
without an API key.
"""

from __future__ import annotations

import json
from datetime import date

import anthropic
import httpx
import pytest

from workflow_agent.agent import WorkflowAgent
from workflow_agent.services import build_services
from workflow_agent.store import RequestStore

TODAY = date(2026, 8, 13)


def _message(content: list[dict], stop_reason: str = "end_turn") -> dict:
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 100, "output_tokens": 20},
    }


def _agent_with_responses(responses: list[dict], employee_id: str = "E1001"):
    """Build an agent whose HTTP layer replays `responses` in order."""
    sent: list[dict] = []
    remaining = list(responses)

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content))
        payload = remaining.pop(0) if remaining else _message([{"type": "text", "text": "done"}])
        return httpx.Response(200, json=payload)

    client = anthropic.Anthropic(
        api_key="test-key",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    store = RequestStore(":memory:")
    services = build_services(employee_id=employee_id, today=TODAY, store=store)
    return WorkflowAgent(services, client=client), sent, store


def test_single_turn_without_tools():
    agent, sent, store = _agent_with_responses(
        [_message([{"type": "text", "text": "Which system do you need access to?"}])]
    )
    try:
        turn = agent.send("I need access to something.")
    finally:
        store.close()

    assert turn.text == "Which system do you need access to?"
    assert turn.tool_calls == []
    assert turn.stop_reason == "end_turn"
    assert (turn.input_tokens, turn.output_tokens) == (100, 20)
    assert len(sent) == 1
    assert sent[0]["messages"][-1]["content"] == "I need access to something."


def test_tool_call_is_executed_and_captured():
    agent, sent, store = _agent_with_responses(
        [
            _message(
                [
                    {"type": "text", "text": "Let me pull that up."},
                    {
                        "type": "tool_use",
                        "id": "toolu_1",
                        "name": "describe_workflow",
                        "input": {"workflow_id": "time.missed_punch"},
                    },
                ],
                stop_reason="tool_use",
            ),
            _message([{"type": "text", "text": "I need the date, punch type, and correct time."}]),
        ]
    )
    try:
        turn = agent.send("I forgot to clock out.")
    finally:
        store.close()

    assert turn.text == "I need the date, punch type, and correct time."
    assert len(turn.tool_calls) == 1

    call = turn.tool_calls[0]
    assert call.name == "describe_workflow"
    assert call.input == {"workflow_id": "time.missed_punch"}
    # The real tool ran, so its real output is captured.
    assert json.loads(call.result)["routes_to_queue"] == "Timekeeping"

    # Two API calls, and the second one carries the tool result back.
    assert len(sent) == 2
    assert sent[1]["messages"][-1]["content"][0]["type"] == "tool_result"

    # Usage accumulates across both rounds.
    assert (turn.input_tokens, turn.output_tokens) == (200, 40)


def test_submitted_request_actually_lands_in_the_store():
    fields = {
        "work_date": "2026-08-11",
        "punch_type": "clock out",
        "correct_time": "17:30",
        "reason": "Register line ran long.",
    }
    agent, _sent, store = _agent_with_responses(
        [
            _message(
                [
                    {
                        "type": "tool_use",
                        "id": "toolu_1",
                        "name": "submit_request",
                        "input": {
                            "workflow_id": "time.missed_punch",
                            "fields_json": json.dumps(fields),
                            "summary": "Add a 17:30 clock-out for 2026-08-11.",
                        },
                    }
                ],
                stop_reason="tool_use",
            ),
            _message([{"type": "text", "text": "Filed as REQ-TIME-0001, pending your manager."}]),
        ]
    )
    try:
        turn = agent.send("File the missed punch.")
        filed = store.list_for_employee("E1001")
    finally:
        store.close()

    assert json.loads(turn.tool_calls[0].result)["filed"] is True
    assert len(filed) == 1
    assert filed[0].id == "REQ-TIME-0001"
    assert filed[0].fields == fields


def test_history_is_mirrored_across_turns():
    agent, sent, store = _agent_with_responses(
        [
            _message([{"type": "text", "text": "First answer."}]),
            _message([{"type": "text", "text": "Second answer."}]),
        ]
    )
    try:
        agent.send("First question.")
        agent.send("Second question.")
    finally:
        store.close()

    roles = [m["role"] for m in agent.messages]
    assert roles == ["user", "assistant", "user", "assistant"]
    # The second request replays the whole conversation.
    assert len(sent[1]["messages"]) == 3


def test_refusal_is_handled_without_reading_content():
    agent, _sent, store = _agent_with_responses([_message([], stop_reason="refusal")])
    try:
        turn = agent.send("Do something disallowed.")
    finally:
        store.close()

    assert turn.refused
    assert "can't help" in turn.text


def test_reset_clears_history():
    agent, _sent, store = _agent_with_responses([_message([{"type": "text", "text": "Hi."}])])
    try:
        agent.send("Hello.")
        assert agent.messages
        agent.reset()
    finally:
        store.close()

    assert agent.messages == []


def test_system_prompt_names_the_signed_in_employee():
    agent, _sent, store = _agent_with_responses([], employee_id="E2001")
    try:
        prompt = agent.system_prompt()
    finally:
        store.close()

    assert "Toby Okafor" in prompt
    assert "Lena Ortiz" in prompt  # their manager
    assert TODAY.isoformat() in prompt
    for domain in ("sales", "it", "hr", "time"):
        assert domain in prompt


@pytest.mark.parametrize("employee_id", ["E1001", "E2001", "E3001"])
def test_system_prompt_renders_for_every_demo_user(employee_id):
    agent, _sent, store = _agent_with_responses([], employee_id=employee_id)
    try:
        assert "{" not in agent.system_prompt()  # no unfilled template slots
    finally:
        store.close()

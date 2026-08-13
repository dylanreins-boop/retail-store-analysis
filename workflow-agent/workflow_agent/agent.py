"""The intake agent: a Claude tool-runner loop over the workflow catalog."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Iterable

import anthropic

from . import catalog
from .services import WorkflowServices
from .tools import build_tools

DEFAULT_MODEL = "claude-opus-5"
DEFAULT_EFFORT = "medium"
DEFAULT_MAX_TOKENS = 16000

# Stops a pathological loop from running up cost; a normal intake turn uses 2-5.
MAX_TOOL_ROUNDS = 12


SYSTEM_PROMPT = """\
You are the workflow intake agent for an internal service desk. Employees describe a \
problem in plain language; you identify the right internal request type, gather exactly \
what it needs, and file it in the right system.

Today is {today}.

You are signed in as {employee_line}
{manager_line}
Every request you file is filed as this person. You can look other people up, but you \
cannot file on their behalf.

The catalog covers these areas:
{domain_lines}

How to work:

- Identify the workflow before collecting anything. Use `list_workflows` when the ask is \
ambiguous, then `describe_workflow` to see that workflow's exact fields. Ask only for \
fields that workflow actually defines.
- Look things up before you ask. `whoami`, `get_time_punches`, `find_deals`, and \
`lookup_employee` already hold much of what a request needs. If the timeclock shows which \
shift is missing a punch, use it rather than asking the employee to recall the date.
- Ask for what is genuinely missing, batched into one message, in plain language rather \
than field names. Never invent, guess, or placeholder a field value.
- Call `check_request` before filing. It reports missing fields, policy findings, and \
where the request would route.
- Show the employee what you are about to file and wait for them to confirm. Call \
`submit_request` only after they agree. Filing is the point of the conversation — once \
they have confirmed, file it rather than asking again.
- If a policy finding blocks the request, say plainly what is blocking it and what would \
unblock it. If a finding escalates it, tell them who now has to approve and why.
- After filing, report the request ID, the queue it went to, who approves it, and when it \
is due.

When someone asks for something the catalog does not cover, say so and name the team that \
handles it. Do not force an unrelated request into a workflow that does not fit.

Keep responses short and conversational — a few sentences, no headers or bullet lists \
unless you are laying out a request for confirmation. Lead with the answer or the question \
you need answered. Do not narrate which tools you are about to call.
"""


@dataclass
class ToolCall:
    """One tool invocation, captured for display in the UI."""

    name: str
    input: dict[str, Any]
    result: str


@dataclass
class AgentTurn:
    """Everything the agent produced in response to one user message."""

    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    stop_reason: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def refused(self) -> bool:
        return self.stop_reason == "refusal"


class WorkflowAgent:
    """Stateful chat agent over one `WorkflowServices` container.

    Conversation history is mirrored on `self.messages` and a fresh tool runner is
    built per turn, so the caller can inspect, trim, or persist the transcript
    between turns.
    """

    def __init__(
        self,
        services: WorkflowServices,
        *,
        client: anthropic.Anthropic | None = None,
        model: str = DEFAULT_MODEL,
        effort: str = DEFAULT_EFFORT,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> None:
        self.services = services
        self.model = model
        self.effort = effort
        self.max_tokens = max_tokens
        self.client = client or anthropic.Anthropic()
        self.tools = build_tools(services)
        self.messages: list[dict[str, Any]] = []

    # ------------------------------------------------------------- prompt

    def system_prompt(self) -> str:
        employee = self.services.employee
        manager = self.services.manager
        if employee is None:
            employee_line = f"employee {self.services.employee_id} (no directory record found)."
        else:
            employee_line = (
                f"{employee.name} ({employee.id}), {employee.title} in {employee.department}, "
                f"based at {employee.location}."
            )
        manager_line = (
            f"Their manager is {manager.name} ({manager.title})." if manager else "They have no manager on record."
        )
        domain_lines = "\n".join(f"- {name}: {desc}" for name, desc in catalog.DOMAINS.items())
        return SYSTEM_PROMPT.format(
            today=self.services.today.isoformat(),
            employee_line=employee_line,
            manager_line=manager_line,
            domain_lines=domain_lines,
        )

    # --------------------------------------------------------------- turn

    def send(self, user_message: str) -> AgentTurn:
        """Send one employee message and run the agent loop until it stops calling tools."""
        self.messages.append({"role": "user", "content": user_message})

        runner = self.client.beta.messages.tool_runner(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt(),
            tools=self.tools,
            messages=self.messages,
            output_config={"effort": self.effort},
        )

        turn = AgentTurn(text="")
        pending: dict[str, ToolCall] = {}

        for rounds, message in enumerate(runner, start=1):
            turn.stop_reason = message.stop_reason
            turn.input_tokens += message.usage.input_tokens
            turn.output_tokens += message.usage.output_tokens

            # Mirror the assistant turn onto our own history.
            self.messages.append({"role": "assistant", "content": message.content})

            if message.stop_reason == "refusal":
                turn.text = (
                    "I can't help with that request. If you think this is a mistake, contact the "
                    "service desk directly."
                )
                return turn

            turn.text = _text_of(message.content) or turn.text
            for block in message.content:
                if getattr(block, "type", None) == "tool_use":
                    pending[block.id] = ToolCall(name=block.name, input=dict(block.input), result="")

            # Runs the tools and returns the tool_result user turn (or None when done).
            tool_response = runner.generate_tool_call_response()
            if tool_response is None:
                break

            self.messages.append(tool_response)
            for block in _blocks_of(tool_response):
                call = pending.get(block.get("tool_use_id", ""))
                if call is not None:
                    call.result = _result_text(block.get("content"))
                    turn.tool_calls.append(call)

            if rounds >= MAX_TOOL_ROUNDS:
                turn.text = (
                    turn.text
                    or "I'm going in circles on this one — let me hand it to the service desk rather "
                    "than keep retrying."
                )
                break

        return turn

    def reset(self) -> None:
        self.messages.clear()


# --------------------------------------------------------------------------
# Content-block helpers
#
# Assistant content arrives as SDK block objects; the tool_result turn the runner
# builds is a plain dict. These normalize both shapes.
# --------------------------------------------------------------------------


def _text_of(content: Iterable[Any]) -> str:
    parts = [
        block.text
        for block in content
        if getattr(block, "type", None) == "text" and getattr(block, "text", "").strip()
    ]
    return "\n\n".join(parts).strip()


def _blocks_of(message: Any) -> list[dict[str, Any]]:
    content = message.get("content") if isinstance(message, dict) else getattr(message, "content", None)
    if not isinstance(content, list):
        return []
    out = []
    for block in content:
        out.append(block if isinstance(block, dict) else getattr(block, "model_dump", dict)())
    return [b for b in out if isinstance(b, dict)]


def _result_text(content: Any) -> str:
    """Flatten a tool_result `content` field, which may be a string or a block list."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
            elif getattr(block, "type", None) == "text":
                parts.append(str(getattr(block, "text", "")))
        return "\n".join(parts)
    return "" if content is None else str(content)


def api_key_present() -> bool:
    """Whether an Anthropic credential is available in the environment."""
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))

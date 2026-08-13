"""Workflow Agent — AI intake and routing for internal company requests."""

from .agent import AgentTurn, ToolCall, WorkflowAgent
from .models import Employee, Finding, Request, WorkflowDef
from .services import WorkflowServices, build_services
from .store import RequestStore

__version__ = "0.1.0"

__all__ = [
    "WorkflowAgent",
    "AgentTurn",
    "ToolCall",
    "WorkflowServices",
    "build_services",
    "RequestStore",
    "WorkflowDef",
    "Request",
    "Employee",
    "Finding",
    "__version__",
]

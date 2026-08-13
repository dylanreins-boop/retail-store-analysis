"""SQLite-backed request store.

Doubles as the `TicketingBackend` implementation: filed requests and their status
history live here. Pass `":memory:"` for tests.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .models import Finding, Request

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    id             TEXT PRIMARY KEY,
    workflow_id    TEXT NOT NULL,
    employee_id    TEXT NOT NULL,
    summary        TEXT NOT NULL,
    fields_json    TEXT NOT NULL,
    queue          TEXT NOT NULL,
    approver_role  TEXT,
    system         TEXT NOT NULL,
    status         TEXT NOT NULL,
    findings_json  TEXT NOT NULL,
    created_at     TEXT NOT NULL,
    due_at         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS request_events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id  TEXT NOT NULL REFERENCES requests(id),
    at          TEXT NOT NULL,
    status      TEXT NOT NULL,
    note        TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_requests_employee ON requests(employee_id);
CREATE INDEX IF NOT EXISTS idx_events_request ON request_events(request_id);
"""


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RequestStore:
    """Thread-safe SQLite store for filed workflow requests."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    # ------------------------------------------------------------- helpers

    def _next_id(self, workflow_id: str) -> str:
        """Sequential per-domain ticket IDs, e.g. REQ-TIME-0007."""
        domain = workflow_id.split(".", 1)[0].upper()
        row = self._conn.execute(
            "SELECT COUNT(*) AS n FROM requests WHERE workflow_id LIKE ?",
            (f"{domain.lower()}.%",),
        ).fetchone()
        return f"REQ-{domain}-{row['n'] + 1:04d}"

    @staticmethod
    def _row_to_request(row: sqlite3.Row) -> Request:
        return Request(
            id=row["id"],
            workflow_id=row["workflow_id"],
            employee_id=row["employee_id"],
            summary=row["summary"],
            fields=json.loads(row["fields_json"]),
            queue=row["queue"],
            approver_role=row["approver_role"],
            system=row["system"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
            due_at=datetime.fromisoformat(row["due_at"]),
            findings=[Finding(**f) for f in json.loads(row["findings_json"])],
        )

    # -------------------------------------------------- TicketingBackend API

    def create(self, request: Request) -> Request:
        with self._lock:
            if not request.id:
                request.id = self._next_id(request.workflow_id)
            self._conn.execute(
                """
                INSERT INTO requests (id, workflow_id, employee_id, summary, fields_json,
                                      queue, approver_role, system, status, findings_json,
                                      created_at, due_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request.id,
                    request.workflow_id,
                    request.employee_id,
                    request.summary,
                    json.dumps(request.fields),
                    request.queue,
                    request.approver_role,
                    request.system,
                    request.status,
                    json.dumps([f.to_dict() for f in request.findings]),
                    request.created_at.isoformat(),
                    request.due_at.isoformat(),
                ),
            )
            self._conn.execute(
                "INSERT INTO request_events (request_id, at, status, note) VALUES (?, ?, ?, ?)",
                (
                    request.id,
                    request.created_at.isoformat(),
                    request.status,
                    f"Filed and routed to {request.queue}.",
                ),
            )
            self._conn.commit()
        return request

    def get(self, request_id: str) -> Request | None:
        row = self._conn.execute(
            "SELECT * FROM requests WHERE id = ?", (request_id.strip().upper(),)
        ).fetchone()
        return self._row_to_request(row) if row else None

    def list_for_employee(self, employee_id: str, limit: int = 25) -> list[Request]:
        rows = self._conn.execute(
            "SELECT * FROM requests WHERE employee_id = ? ORDER BY created_at DESC LIMIT ?",
            (employee_id.strip().upper(), limit),
        ).fetchall()
        return [self._row_to_request(r) for r in rows]

    def list_all(self, limit: int = 100) -> list[Request]:
        rows = self._conn.execute(
            "SELECT * FROM requests ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [self._row_to_request(r) for r in rows]

    def advance(self, request_id: str, status: str, note: str) -> Request | None:
        rid = request_id.strip().upper()
        with self._lock:
            cursor = self._conn.execute(
                "UPDATE requests SET status = ? WHERE id = ?", (status, rid)
            )
            if cursor.rowcount == 0:
                return None
            self._conn.execute(
                "INSERT INTO request_events (request_id, at, status, note) VALUES (?, ?, ?, ?)",
                (rid, _utcnow().isoformat(), status, note),
            )
            self._conn.commit()
        return self.get(rid)

    # ------------------------------------------------------------- extras

    def events(self, request_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT at, status, note FROM request_events WHERE request_id = ? ORDER BY id",
            (request_id.strip().upper(),),
        ).fetchall()
        return [dict(r) for r in rows]

    def close(self) -> None:
        with self._lock:
            self._conn.close()


def build_request(
    *,
    workflow_id: str,
    employee_id: str,
    summary: str,
    fields: dict[str, Any],
    queue: str,
    approver_role: str | None,
    system: str,
    sla_hours: int,
    findings: list[Finding],
) -> Request:
    """Assemble a `Request` with derived status and SLA due date."""
    created = _utcnow()
    status = "pending_approval" if approver_role else "submitted"
    return Request(
        id="",
        workflow_id=workflow_id,
        employee_id=employee_id,
        summary=summary,
        fields=fields,
        queue=queue,
        approver_role=approver_role,
        system=system,
        status=status,
        created_at=created,
        due_at=created + timedelta(hours=sla_hours),
        findings=findings,
    )

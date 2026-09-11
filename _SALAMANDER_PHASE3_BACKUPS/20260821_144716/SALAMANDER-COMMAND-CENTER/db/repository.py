"""Repository layer for Salamander Command Center operational state."""

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.models import HealthState, ProjectRecord
from db.connection import get_connection
from events.models import EventSeverity, EventStatus, SalamanderEvent


class Repository:
    """Type-safe repository providing atomic CRUD on operational entities."""

    def __init__(self, db_file=None):
        self.db_file = db_file

    # ==================== EVENTS ====================
    def save_event(self, event: SalamanderEvent) -> None:
        with get_connection(self.db_file) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO events 
                (event_id, timestamp, source, project, event_type, severity, status, correlation_id, payload_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.timestamp.isoformat(),
                    event.source,
                    event.project,
                    event.event_type,
                    event.severity.value,
                    event.status.value,
                    event.correlation_id,
                    json.dumps(event.payload),
                )
            )

    def get_event_by_id(self, event_id: str) -> Optional[SalamanderEvent]:
        with get_connection(self.db_file) as conn:
            row = conn.execute("SELECT * FROM events WHERE event_id = ?", (event_id,)).fetchone()
            if not row:
                return None
            return self._row_to_event(row)

    def get_events(
        self,
        limit: int = 50,
        project: Optional[str] = None,
        severity: Optional[str] = None,
        event_type: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> List[SalamanderEvent]:
        query = "SELECT * FROM events WHERE 1=1"
        params = []

        if project:
            query += " AND LOWER(project) = LOWER(?)"
            params.append(project)
        if severity:
            query += " AND severity = ?"
            params.append(severity)
        if event_type:
            query += " AND event_type LIKE ?"
            params.append(f"%{event_type}%")
        if correlation_id:
            query += " AND correlation_id = ?"
            params.append(correlation_id)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        with get_connection(self.db_file) as conn:
            rows = conn.execute(query, params).fetchall()
            return [self._row_to_event(r) for r in rows]

    def _row_to_event(self, row) -> SalamanderEvent:
        return SalamanderEvent(
            event_id=row["event_id"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            source=row["source"],
            project=row["project"],
            event_type=row["event_type"],
            severity=EventSeverity(row["severity"]),
            status=EventStatus(row["status"]),
            correlation_id=row["correlation_id"],
            payload=json.loads(row["payload_json"] or "{}"),
        )

    # ==================== JOBS & JOB RUNS ====================
    def save_job(self, job_dict: dict) -> None:
        with get_connection(self.db_file) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO jobs 
                (job_id, name, type, source, schedule, enabled, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_dict["job_id"],
                    job_dict["name"],
                    job_dict["type"],
                    job_dict["source"],
                    job_dict.get("schedule"),
                    1 if job_dict.get("enabled", True) else 0,
                    job_dict["status"],
                    job_dict["created_at"],
                    job_dict["updated_at"],
                )
            )

    def get_jobs(self) -> List[dict]:
        with get_connection(self.db_file) as conn:
            rows = conn.execute("SELECT * FROM jobs ORDER BY name ASC").fetchall()
            return [dict(r) for r in rows]

    def get_job_by_id(self, job_id: str) -> Optional[dict]:
        with get_connection(self.db_file) as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            return dict(row) if row else None

    def save_job_run(self, run_dict: dict) -> None:
        with get_connection(self.db_file) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO job_runs 
                (run_id, job_id, started_at, completed_at, status, duration, records_processed, error, correlation_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_dict["run_id"],
                    run_dict["job_id"],
                    run_dict["started_at"],
                    run_dict.get("completed_at"),
                    run_dict["status"],
                    run_dict.get("duration", 0.0),
                    run_dict.get("records_processed", 0),
                    run_dict.get("error"),
                    run_dict["correlation_id"],
                )
            )

    def get_job_runs(self, job_id: Optional[str] = None, limit: int = 50) -> List[dict]:
        query = "SELECT * FROM job_runs"
        params = []
        if job_id:
            query += " WHERE job_id = ?"
            params.append(job_id)
        query += " ORDER BY started_at DESC LIMIT ?"
        params.append(limit)

        with get_connection(self.db_file) as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    # ==================== HEALTH SNAPSHOTS ====================
    def save_health_snapshot(self, system: str, component: str, status: str, metrics: dict) -> None:
        with get_connection(self.db_file) as conn:
            conn.execute(
                """
                INSERT INTO health_snapshots (timestamp, system, component, status, metrics_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    datetime.now(timezone.utc).isoformat(),
                    system,
                    component,
                    status,
                    json.dumps(metrics, default=str),
                )
            )

    def get_health_history(self, system: Optional[str] = None, limit: int = 50) -> List[dict]:
        query = "SELECT * FROM health_snapshots"
        params = []
        if system:
            query += " WHERE system = ?"
            params.append(system)
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        with get_connection(self.db_file) as conn:
            rows = conn.execute(query, params).fetchall()
            results = []
            for r in rows:
                item = dict(r)
                item["metrics"] = json.loads(item.pop("metrics_json") or "{}")
                results.append(item)
            return results

    # ==================== COMMAND HISTORY ====================
    def save_command_run(
        self,
        command_id: str,
        operator: str,
        command: str,
        target: str,
        arguments: dict,
        result: Any,
        duration: float,
        status: str,
        correlation_id: str,
    ) -> None:
        with get_connection(self.db_file) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO commands
                (command_id, timestamp, operator, command, target, arguments_json, result_json, duration, status, correlation_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    command_id,
                    datetime.now(timezone.utc).isoformat(),
                    operator,
                    command,
                    target,
                    json.dumps(arguments, default=str),
                    json.dumps(result if isinstance(result, (dict, list, str, int, float, bool)) else str(result), default=str),
                    duration,
                    status,
                    correlation_id,
                )
            )

    def get_command_history(self, limit: int = 50) -> List[dict]:
        with get_connection(self.db_file) as conn:
            rows = conn.execute("SELECT * FROM commands ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
            results = []
            for r in rows:
                item = dict(r)
                item["arguments"] = json.loads(item.pop("arguments_json") or "{}")
                try:
                    item["result"] = json.loads(item.pop("result_json") or "null")
                except Exception:
                    pass
                results.append(item)
            return results

    # ==================== CORRELATION ENGINE ====================
    def get_correlation_trace(self, correlation_id: str) -> Dict[str, Any]:
        with get_connection(self.db_file) as conn:
            evts = conn.execute("SELECT * FROM events WHERE correlation_id = ? ORDER BY timestamp ASC", (correlation_id,)).fetchall()
            runs = conn.execute("SELECT * FROM job_runs WHERE correlation_id = ? ORDER BY started_at ASC", (correlation_id,)).fetchall()
            cmds = conn.execute("SELECT * FROM commands WHERE correlation_id = ? ORDER BY timestamp ASC", (correlation_id,)).fetchall()

            return {
                "correlation_id": correlation_id,
                "events_count": len(evts),
                "job_runs_count": len(runs),
                "commands_count": len(cmds),
                "events": [self._row_to_event(e).model_dump() for e in evts],
                "job_runs": [dict(r) for r in runs],
                "commands": [dict(c) for c in cmds],
            }


repo = Repository()

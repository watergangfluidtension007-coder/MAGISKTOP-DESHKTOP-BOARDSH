"""Audit logging framework for Salamander Command Center."""

import uuid
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Deque, Dict, List, Optional
from pydantic import BaseModel, Field
from core.config import settings


class AuditRecord(BaseModel):
    """
    Normalized audit record:
    audit_id, timestamp, operator, action, target, result, correlation_id
    """
    audit_id: str = Field(default_factory=lambda: f"aud_{uuid.uuid4().hex[:12]}")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    operator: str = "system"
    action: str = "read"
    target: str = "all"
    result: str = "success"
    correlation_id: str = Field(default_factory=lambda: f"corr_{uuid.uuid4().hex[:8]}")
    details: Dict[str, Any] = Field(default_factory=dict)


class AuditLogger:
    """In-memory and file-backed audit trail logger."""

    def __init__(self, max_history: int = 1000):
        self._history: Deque[AuditRecord] = deque(maxlen=max_history)
        self._log_path: Path = settings.audit_log_file
        self._init_storage()

    def _init_storage(self) -> None:
        try:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._log_path.exists():
                self._log_path.touch()
        except Exception:
            pass

    def log(
        self,
        action: str,
        target: str,
        result: str = "success",
        operator: str = "system",
        correlation_id: Optional[str] = None,
        details: Optional[dict] = None
    ) -> AuditRecord:
        """Create and record an audit entry."""
        kwargs = {
            "action": action,
            "target": target,
            "result": result,
            "operator": operator,
            "details": details or {}
        }
        if correlation_id:
            kwargs["correlation_id"] = correlation_id
            
        record = AuditRecord(**kwargs)
        self._history.appendleft(record)
        
        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write(record.model_dump_json() + "\n")
        except Exception:
            pass

        return record

    def get_records(self, limit: int = 50, action: Optional[str] = None) -> List[AuditRecord]:
        """Fetch recent audit records with optional filtering."""
        filtered = list(self._history)
        if action:
            filtered = [r for r in filtered if action.lower() in r.action.lower()]
        return filtered[:limit]


# Global Audit Logger
audit_logger = AuditLogger()

"""Normalized event model for Salamander Command Center."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class EventSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class EventStatus(str, Enum):
    NEW = "new"
    PROCESSED = "processed"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class SalamanderEvent(BaseModel):
    """
    Normalized event model:
    event_id, timestamp, source, project, event_type, severity, status, correlation_id, payload
    """
    event_id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:12]}")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = "command-center"
    project: str = "SALAMANDER-COMMAND-CENTER"
    event_type: str = "system.notification"
    severity: EventSeverity = EventSeverity.INFO
    status: EventStatus = EventStatus.NEW
    correlation_id: str = Field(default_factory=lambda: f"corr_{uuid.uuid4().hex[:8]}")
    payload: Dict[str, Any] = Field(default_factory=dict)

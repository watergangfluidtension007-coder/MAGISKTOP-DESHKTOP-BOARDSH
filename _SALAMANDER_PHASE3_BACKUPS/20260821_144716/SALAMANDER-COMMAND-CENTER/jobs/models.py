"""Normalized Job and JobRun models for Salamander Command Center."""

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class JobType(str, Enum):
    INGESTION = "ingestion"
    PROCESSING = "processing"
    MONITORING = "monitoring"
    MAINTENANCE = "maintenance"
    DIAGNOSTIC = "diagnostic"


class JobState(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    DISABLED = "disabled"


class Job(BaseModel):
    """Normalized operational job definition."""
    job_id: str
    name: str
    type: JobType
    source: str
    schedule: Optional[str] = None
    enabled: bool = True
    status: JobState = JobState.IDLE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class JobRun(BaseModel):
    """Execution record for a specific job run."""
    run_id: str
    job_id: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None
    status: JobState
    duration: float = 0.0
    records_processed: int = 0
    error: Optional[str] = None
    correlation_id: str

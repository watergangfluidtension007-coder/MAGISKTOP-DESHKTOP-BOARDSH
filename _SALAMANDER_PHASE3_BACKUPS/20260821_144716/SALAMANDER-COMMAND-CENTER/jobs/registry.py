"""Catalog of registered operational jobs."""

from datetime import datetime, timezone
from typing import Dict, List, Optional
from jobs.models import Job, JobType, JobState

REGISTERED_JOBS: Dict[str, Job] = {
    "job_collector_sync": Job(
        job_id="job_collector_sync",
        name="Scientific Collector Ingestion Sync",
        type=JobType.INGESTION,
        source="MAGISKTOP-SCIENTIFIC-CORE",
        schedule="0 */2 * * *",
        enabled=True,
        status=JobState.IDLE,
    ),
    "job_pipeline_monitor": Job(
        job_id="job_pipeline_monitor",
        name="Data Pipeline & Anomaly Monitor",
        type=JobType.PROCESSING,
        source="MAGISKTOP-SCIENTIFIC-CORE",
        schedule="*/15 * * * *",
        enabled=True,
        status=JobState.IDLE,
    ),
    "job_health_snapshot": Job(
        job_id="job_health_snapshot",
        name="Composite Health Snapshot Record",
        type=JobType.MONITORING,
        source="SALAMANDER-COMMAND-CENTER",
        schedule="*/5 * * * *",
        enabled=True,
        status=JobState.IDLE,
    ),
    "job_ecosystem_refresh": Job(
        job_id="job_ecosystem_refresh",
        name="Project Ecosystem Discovery Sweep",
        type=JobType.MAINTENANCE,
        source="SALAMANDER-COMMAND-CENTER",
        schedule="0 * * * *",
        enabled=True,
        status=JobState.IDLE,
    ),
    "job_diagnostics_sweep": Job(
        job_id="job_diagnostics_sweep",
        name="Full End-to-End Diagnostics Sweep",
        type=JobType.DIAGNOSTIC,
        source="SALAMANDER-COMMAND-CENTER",
        schedule="manual",
        enabled=True,
        status=JobState.IDLE,
    ),
}

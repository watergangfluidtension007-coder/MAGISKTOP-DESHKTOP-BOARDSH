"""Job execution engine with correlation tracking and SQLite persistence."""

import time
import uuid
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional

from db.repository import repo
from events.bus import event_bus
from events.models import EventSeverity
from jobs.models import Job, JobRun, JobState
from jobs.registry import REGISTERED_JOBS
from monitoring.health_checker import health_checker
from registry.store import project_registry


class JobRunner:
    """Safely executes registered operational jobs."""

    def __init__(self):
        self._init_jobs_in_db()

    def _init_jobs_in_db(self) -> None:
        for job in REGISTERED_JOBS.values():
            repo.save_job({
                "job_id": job.job_id,
                "name": job.name,
                "type": job.type.value,
                "source": job.source,
                "schedule": job.schedule,
                "enabled": job.enabled,
                "status": job.status.value,
                "created_at": job.created_at.isoformat(),
                "updated_at": job.updated_at.isoformat(),
            })

    def get_all_jobs(self) -> List[dict]:
        jobs = repo.get_jobs()
        if not jobs:
            self._init_jobs_in_db()
            jobs = repo.get_jobs()
        return jobs

    def get_job_by_id(self, job_id: str) -> Optional[dict]:
        return repo.get_job_by_id(job_id)

    def get_job_runs(self, job_id: Optional[str] = None, limit: int = 50) -> List[dict]:
        return repo.get_job_runs(job_id=job_id, limit=limit)

    def run_job(self, job_id: str, correlation_id: Optional[str] = None) -> JobRun:
        job_data = self.get_job_by_id(job_id)
        if not job_data:
            raise ValueError(f"Job '{job_id}' not found in registry.")

        corr_id = correlation_id or f"corr_{uuid.uuid4().hex[:8]}"
        run_id = f"run_{uuid.uuid4().hex[:10]}"
        started_at = datetime.now(timezone.utc)

        # Emit start event
        event_bus.emit(
            event_type="job.started",
            project=job_data["source"],
            severity=EventSeverity.INFO,
            correlation_id=corr_id,
            payload={"job_id": job_id, "name": job_data["name"], "run_id": run_id}
        )

        records_processed = 0
        error_msg = None
        status = JobState.COMPLETED

        start_time = time.time()
        try:
            # Execute actual internal routine
            if job_id == "job_collector_sync":
                from adapters.scientific_core import ScientificCoreAdapter
                adapter = ScientificCoreAdapter()
                collectors = adapter.get_collectors()
                records_processed = sum(c.observation_count for c in collectors)
            elif job_id == "job_pipeline_monitor":
                from adapters.scientific_core import ScientificCoreAdapter
                adapter = ScientificCoreAdapter()
                pipelines = adapter.get_pipelines()
                records_processed = sum(p.items_processed for p in pipelines)
            elif job_id == "job_health_snapshot":
                report = health_checker.check_all()
                repo.save_health_snapshot("system", "host", report.host_status.value, report.details)
                records_processed = 1
            elif job_id == "job_ecosystem_refresh":
                projs = project_registry.refresh()
                records_processed = len(projs)
            elif job_id == "job_diagnostics_sweep":
                report = health_checker.check_all()
                records_processed = len(report.details)
            else:
                records_processed = 1
        except Exception as e:
            status = JobState.FAILED
            error_msg = str(e)

        duration = round(time.time() - start_time, 4)
        completed_at = datetime.now(timezone.utc)

        run = JobRun(
            run_id=run_id,
            job_id=job_id,
            started_at=started_at,
            completed_at=completed_at,
            status=status,
            duration=duration,
            records_processed=records_processed,
            error=error_msg,
            correlation_id=corr_id,
        )

        # Save run to SQLite
        repo.save_job_run({
            "run_id": run.run_id,
            "job_id": run.job_id,
            "started_at": run.started_at.isoformat(),
            "completed_at": run.completed_at.isoformat() if run.completed_at else None,
            "status": run.status.value,
            "duration": run.duration,
            "records_processed": run.records_processed,
            "error": run.error,
            "correlation_id": run.correlation_id,
        })

        # Update Job status
        job_data["status"] = status.value
        job_data["updated_at"] = completed_at.isoformat()
        repo.save_job(job_data)

        # Emit completion / failure event
        event_type = "job.completed" if status == JobState.COMPLETED else "job.failed"
        severity = EventSeverity.INFO if status == JobState.COMPLETED else EventSeverity.ERROR
        event_bus.emit(
            event_type=event_type,
            project=job_data["source"],
            severity=severity,
            correlation_id=corr_id,
            payload={
                "job_id": job_id,
                "run_id": run_id,
                "duration": duration,
                "records_processed": records_processed,
                "error": error_msg,
            }
        )

        return run


job_runner = JobRunner()

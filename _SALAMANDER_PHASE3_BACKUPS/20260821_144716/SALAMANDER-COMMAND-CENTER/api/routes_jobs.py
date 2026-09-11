"""Job and Job-Run management endpoints for Salamander Command Center."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from jobs.models import Job, JobRun
from jobs.runner import job_runner

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


class JobRunTriggerRequest(BaseModel):
    correlation_id: Optional[str] = None


@router.get("", response_model=List[dict])
def list_jobs():
    """List all registered operational jobs."""
    return job_runner.get_all_jobs()


@router.get("/{job_id}", response_model=dict)
def get_job(job_id: str):
    """Get metadata for a specific job."""
    job = job_runner.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")
    return job


@router.get("/{job_id}/runs", response_model=List[dict])
def get_job_runs(job_id: str, limit: int = Query(50, ge=1, le=200)):
    """Get execution history for a specific job."""
    job = job_runner.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")
    return job_runner.get_job_runs(job_id=job_id, limit=limit)


@router.post("/{job_id}/run", response_model=JobRun)
def trigger_job(job_id: str, req: Optional[JobRunTriggerRequest] = None):
    """Safely trigger execution of a registered operational job."""
    try:
        corr_id = req.correlation_id if req else None
        return job_runner.run_job(job_id=job_id, correlation_id=corr_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

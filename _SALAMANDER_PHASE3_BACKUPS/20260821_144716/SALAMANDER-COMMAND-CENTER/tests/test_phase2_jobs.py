"""Tests for normalized job model, execution, and runs history."""

import pytest
from jobs.models import JobState, JobType
from jobs.runner import job_runner


def test_jobs_catalog_loaded():
    jobs = job_runner.get_all_jobs()
    assert len(jobs) >= 5
    job_ids = [j["job_id"] for j in jobs]
    assert "job_collector_sync" in job_ids
    assert "job_pipeline_monitor" in job_ids
    assert "job_health_snapshot" in job_ids


def test_job_execution_collector_sync():
    run = job_runner.run_job("job_collector_sync", correlation_id="corr_test_job_run")
    assert run.job_id == "job_collector_sync"
    assert run.status == JobState.COMPLETED
    assert run.records_processed >= 0
    assert run.duration >= 0.0
    assert run.correlation_id == "corr_test_job_run"

    runs = job_runner.get_job_runs(job_id="job_collector_sync", limit=5)
    assert len(runs) >= 1
    assert runs[0]["run_id"] == run.run_id


def test_invalid_job_execution_fails_safely():
    with pytest.raises(ValueError):
        job_runner.run_job("non_existent_job_xyz")

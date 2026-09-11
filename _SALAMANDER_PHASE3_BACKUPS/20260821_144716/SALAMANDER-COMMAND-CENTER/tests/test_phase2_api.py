"""Tests for Phase 2 API endpoints."""

import pytest
from starlette.testclient import TestClient
from api.server import app

client = TestClient(app)


def test_api_jobs_endpoints():
    # List jobs
    res = client.get("/api/jobs")
    assert res.status_code == 200
    jobs = res.json()
    assert len(jobs) >= 5

    # Get single job
    job_res = client.get("/api/jobs/job_collector_sync")
    assert job_res.status_code == 200
    assert job_res.json()["job_id"] == "job_collector_sync"

    # Trigger job
    run_res = client.post("/api/jobs/job_health_snapshot/run", json={"correlation_id": "corr_api_run"})
    assert run_res.status_code == 200
    run_data = run_res.json()
    assert run_data["status"] == "completed"
    assert run_data["correlation_id"] == "corr_api_run"

    # Get job runs
    runs_res = client.get("/api/jobs/job_health_snapshot/runs")
    assert runs_res.status_code == 200
    assert len(runs_res.json()) >= 1


def test_api_adapters_endpoints():
    res = client.get("/api/adapters")
    assert res.status_code == 200
    adapters = res.json()
    assert len(adapters) >= 4

    adapter_res = client.get("/api/adapters/scientific_core")
    assert adapter_res.status_code == 200
    assert adapter_res.json()["name"] == "MAGISKTOP-SCIENTIFIC-CORE"


def test_api_nodes_endpoints():
    res = client.get("/api/nodes")
    assert res.status_code == 200
    nodes = res.json()
    assert len(nodes) >= 1

    node_res = client.get("/api/nodes/misanthrope")
    assert node_res.status_code == 200
    assert node_res.json()["metrics"]["hostname"] == "Misanthrope"


def test_api_health_history_endpoint():
    res = client.get("/api/health/history?limit=10")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_api_commands_history_endpoint():
    # Execute a command first
    client.post("/api/commands/run", json={"command": "diagnostics.run"})

    res = client.get("/api/commands/history?limit=10")
    assert res.status_code == 200
    history = res.json()
    assert len(history) >= 1
    assert any(c["command"] == "diagnostics.run" for c in history)


def test_api_science_summary_and_health():
    res_sum = client.get("/api/science/summary")
    assert res_sum.status_code == 200
    assert "raw_observations_count" in res_sum.json()

    res_hlth = client.get("/api/science/health")
    assert res_hlth.status_code == 200
    assert res_hlth.json()["accessible"] is True


def test_api_correlation_trace_endpoint():
    # Trigger run with correlation
    corr = "corr_api_trace_test"
    client.post("/api/jobs/job_collector_sync/run", json={"correlation_id": corr})

    res = client.get(f"/api/correlation/{corr}")
    assert res.status_code == 200
    data = res.json()
    assert data["correlation_id"] == corr
    assert data["job_runs_count"] >= 1

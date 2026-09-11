"""Tests for API layer endpoints."""

import pytest
from starlette.testclient import TestClient
from api.server import app

client = TestClient(app)


def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert "command_center_status" in data
    assert "host_status" in data
    assert data["command_center_status"] == "online"


def test_api_projects_list_and_detail():
    res = client.get("/api/projects")
    assert res.status_code == 200
    projects = res.json()
    assert len(projects) >= 2
    
    # Detail lookup
    detail_res = client.get("/api/projects/MAGISKTOP-SCIENTIFIC-CORE")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["name"] == "MAGISKTOP-SCIENTIFIC-CORE"
    assert detail["project_type"] == "scientific"
    
    # 404 lookup
    not_found_res = client.get("/api/projects/NON_EXISTENT_PROJECT_XYZ")
    assert not_found_res.status_code == 404


def test_api_overview():
    res = client.get("/api/overview")
    assert res.status_code == 200
    data = res.json()
    assert "system" in data
    assert "scientific_core" in data
    assert "projects" in data
    assert "collectors" in data
    assert "pipelines" in data
    assert "discoveries" in data
    assert "events" in data
    assert data["system"]["status"] == "online"


def test_api_systems():
    res = client.get("/api/systems")
    assert res.status_code == 200
    data = res.json()
    assert "local_host" in data
    assert "docker_engine" in data
    assert "telemetry_node" in data


def test_api_science_endpoints():
    res_status = client.get("/api/science/status")
    assert res_status.status_code == 200
    
    res_coll = client.get("/api/science/collectors")
    assert res_coll.status_code == 200
    assert len(res_coll.json()) >= 1
    
    res_pipe = client.get("/api/science/pipelines")
    assert res_pipe.status_code == 200
    assert len(res_pipe.json()) >= 1
    
    res_prov = client.get("/api/science/provenance")
    assert res_prov.status_code == 200
    assert len(res_prov.json()) >= 1
    assert "algorithm" in res_prov.json()[0]


def test_api_commands_allowlist_and_run():
    res_allow = client.get("/api/commands/allowlist")
    assert res_allow.status_code == 200
    allowlist = res_allow.json()
    assert len(allowlist) >= 5
    
    # Valid command run
    res_run = client.post("/api/commands/run", json={"command": "diagnostics.run"})
    assert res_run.status_code == 200
    data = res_run.json()
    assert data["status"] == "success"
    assert "execution_id" in data
    
    # Rejected command run
    res_bad = client.post("/api/commands/run", json={"command": "arbitrary_shell_command"})
    assert res_bad.status_code == 403


def test_api_events():
    res = client.get("/api/events")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

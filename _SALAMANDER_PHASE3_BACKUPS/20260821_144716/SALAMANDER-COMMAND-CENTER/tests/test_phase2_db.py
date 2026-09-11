"""Tests for SQLite persistence layer and repository."""

import pytest
from db.connection import get_connection, init_db
from db.repository import Repository


def test_database_initialization(tmp_path):
    db_file = tmp_path / "test_salamander.db"
    init_db(db_file)
    assert db_file.exists()

    with get_connection(db_file) as conn:
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = [t["name"] for t in tables]
        assert "events" in table_names
        assert "jobs" in table_names
        assert "job_runs" in table_names
        assert "health_snapshots" in table_names
        assert "commands" in table_names


def test_health_snapshots_persistence(tmp_path):
    db_file = tmp_path / "test_salamander.db"
    repo = Repository(db_file=db_file)
    
    repo.save_health_snapshot("system", "host", "online", {"cpu": 12.5, "mem": 45.0})
    repo.save_health_snapshot("science", "magisktop", "online", {"raw": 4690})

    history = repo.get_health_history(limit=10)
    assert len(history) == 2
    assert history[0]["status"] == "online"
    assert "cpu" in history[1]["metrics"] or "raw" in history[1]["metrics"]


def test_command_history_persistence(tmp_path):
    db_file = tmp_path / "test_salamander.db"
    repo = Repository(db_file=db_file)

    repo.save_command_run(
        command_id="cmd_test01",
        operator="test_op",
        command="diagnostics.run",
        target="system",
        arguments={"flag": True},
        result={"status": "PASS"},
        duration=0.042,
        status="success",
        correlation_id="corr_test01",
    )

    history = repo.get_command_history(limit=5)
    assert len(history) == 1
    assert history[0]["command"] == "diagnostics.run"
    assert history[0]["duration"] == 0.042
    assert history[0]["arguments"]["flag"] is True

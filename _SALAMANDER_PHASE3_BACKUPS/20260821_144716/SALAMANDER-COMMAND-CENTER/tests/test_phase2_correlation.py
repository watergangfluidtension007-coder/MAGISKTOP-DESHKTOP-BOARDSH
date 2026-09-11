"""Tests for correlation ID propagation and operational trace query."""

import pytest
import uuid
from commands.dispatcher import command_dispatcher, CommandExecutionRequest
from db.repository import repo
from events.bus import event_bus
from events.models import EventSeverity
from jobs.runner import job_runner


def test_correlation_trace_end_to_end():
    corr_id = f"corr_trace_{uuid.uuid4().hex[:8]}"

    # 1. Event with correlation ID
    event_bus.emit(
        event_type="collector.started",
        project="MAGISKTOP-SCIENTIFIC-CORE",
        severity=EventSeverity.INFO,
        correlation_id=corr_id,
        payload={"source": "NOAA-Weather"}
    )

    # 2. Job Run with correlation ID
    job_runner.run_job("job_collector_sync", correlation_id=corr_id)

    # 3. Command Execution with correlation ID
    command_dispatcher.execute(CommandExecutionRequest(
        command="collector.status",
        operator="trace_tester",
        correlation_id=corr_id,
    ))

    # Query correlation trace
    trace = repo.get_correlation_trace(corr_id)
    assert trace["correlation_id"] == corr_id
    assert trace["events_count"] >= 1
    assert trace["job_runs_count"] >= 1
    assert trace["commands_count"] >= 1
    assert any(e["event_type"] == "collector.started" for e in trace["events"])

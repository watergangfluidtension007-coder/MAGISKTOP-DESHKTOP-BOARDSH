"""Deterministic local end-to-end demonstration for Salamander Command Center Phase 2."""

import sys
import uuid
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from adapters.scientific_core import ScientificCoreAdapter
from adapters.system import SystemAdapter
from commands.dispatcher import command_dispatcher, CommandExecutionRequest
from db.repository import repo
from events.bus import event_bus
from events.models import EventSeverity
from jobs.runner import job_runner
from monitoring.health_checker import health_checker


def run_demonstration():
    print("=" * 70)
    print(" SALAMANDER COMMAND CENTER // PHASE 2 OPERATIONAL INTEGRATION DEMO")
    print("=" * 70)

    correlation_id = f"corr_demo_{uuid.uuid4().hex[:8]}"
    print(f"\n[INIT] Master Correlation ID: {correlation_id}\n")

    # 1. System health check
    print("[STEP 1] Performing Host System Health Check...")
    sys_adapter = SystemAdapter()
    sys_health = sys_adapter.health()
    sys_metrics = sys_adapter.metrics()
    print(f"         Host: {sys_metrics.get('hostname')} | Health: {sys_health.value} | CPU: {sys_metrics.get('cpu_percent')}% | RAM: {sys_metrics.get('memory_percent')}%")

    # 2. Scientific Core health check
    print("\n[STEP 2] Performing Scientific Core Health & Partition Check...")
    sci_adapter = ScientificCoreAdapter()
    sci_health = sci_adapter.health()
    sci_summary = sci_adapter.get_science_summary()
    print(f"         Scientific Core Status: {sci_health.value}")
    print(f"         Raw: {sci_summary['raw_observations_count']} | Processed: {sci_summary['processed_records_count']} | Discoveries: {sci_summary['discoveries_count']}")

    # 3. Event generated & persisted
    print("\n[STEP 3] Generating Scientific Observation Event with Correlation ID...")
    evt = sci_adapter.emit_scientific_event(
        event_type="collector.completed",
        correlation_id=correlation_id,
        payload={
            "collector": "earth-weather-telemetry",
            "records_ingested": 1420,
            "stream": "NOAA-OpenMeteo-Ingest"
        }
    )
    print(f"         Event ID: {evt.event_id} | Type: {evt.event_type} | Severity: {evt.severity.value}")

    # 4. Verify Event persisted to SQLite
    print("\n[STEP 4] Verifying Event Persistence in SQLite Operational Database...")
    db_evt = repo.get_event_by_id(evt.event_id)
    assert db_evt is not None, "Failed to persist event to SQLite!"
    print(f"         [PASS] SQLite stored event: {db_evt.event_id} (Project: {db_evt.project})")

    # 5. Health snapshot persisted
    print("\n[STEP 5] Recording Multi-System Health Snapshot...")
    health_rep = health_checker.check_all(persist_snapshot=True)
    health_hist = repo.get_health_history(limit=1)
    assert len(health_hist) >= 1, "Failed to persist health snapshot!"
    print(f"         [PASS] Health Snapshot recorded: {health_hist[0]['system']} // {health_hist[0]['component']} -> {health_hist[0]['status']}")

    # 6 & 7. Job execution & Run completed
    print("\n[STEP 6 & 7] Triggering Operational Job (job_collector_sync) with Correlation ID...")
    run = job_runner.run_job("job_collector_sync", correlation_id=correlation_id)
    print(f"         Job Run ID: {run.run_id} | Status: {run.status.value} | Records Processed: {run.records_processed} | Duration: {run.duration}s")

    # 8. Command execution with Correlation ID
    print("\n[STEP 8] Dispatching Allowlisted Command (diagnostics.run) with Correlation ID...")
    cmd_res = command_dispatcher.execute(CommandExecutionRequest(
        command="diagnostics.run",
        operator="demo_operator",
        correlation_id=correlation_id,
    ))
    print(f"         Command Exec ID: {cmd_res.execution_id} | Status: {cmd_res.status} | Duration: {cmd_res.duration}s")

    # 9. Correlation Trace Verification
    print("\n[STEP 9] Verifying Full Correlation Trace across Events, Jobs, and Commands...")
    trace = repo.get_correlation_trace(correlation_id)
    print(f"         Correlation ID: {trace['correlation_id']}")
    print(f"         - Linked Events:    {trace['events_count']}")
    print(f"         - Linked Job Runs:  {trace['job_runs_count']}")
    print(f"         - Linked Commands:  {trace['commands_count']}")
    assert trace['events_count'] >= 1
    assert trace['job_runs_count'] >= 1
    assert trace['commands_count'] >= 1

    print("\n" + "=" * 70)
    print(" [SUCCESS] DETERMINISTIC PHASE 2 OPERATIONAL INTEGRATION TEST PASSED!")
    print("=" * 70)


if __name__ == "__main__":
    run_demonstration()

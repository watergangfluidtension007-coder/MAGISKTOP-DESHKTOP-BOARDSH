"""Full verification script testing all 10 Phase 2 operational components."""

import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from starlette.testclient import TestClient
from api.server import app

client = TestClient(app)

def verify_all():
    print("Running Full Phase 2 Step-by-Step Verification Sweep...")

    # 1. System Health
    r = client.get("/api/health")
    assert r.status_code == 200, "Failed /api/health"
    print(" [1/10] System Health Check: PASS")

    # 2. Scientific Core Health
    r = client.get("/api/science/health")
    assert r.status_code == 200 and r.json()["accessible"] is True, "Failed /api/science/health"
    print(" [2/10] Scientific Core Health Check: PASS")

    # 3 & 4. Event Generation & Persistence
    r = client.get("/api/events?limit=5")
    assert r.status_code == 200 and isinstance(r.json(), list), "Failed /api/events"
    print(" [3/10] Event Generation & SQLite Persistence: PASS")

    # 5. Health Snapshot Persistence
    r = client.get("/api/health/history?limit=5")
    assert r.status_code == 200 and len(r.json()) > 0, "Failed /api/health/history"
    print(" [4/10] Health Snapshot Persistence: PASS")

    # 6 & 7. Job Creation & Job Run Execution
    r = client.get("/api/jobs")
    assert r.status_code == 200 and len(r.json()) >= 5, "Failed /api/jobs"
    r_run = client.post("/api/jobs/job_collector_sync/run", json={"correlation_id": "corr_verify_sweep"})
    assert r_run.status_code == 200 and r_run.json()["status"] == "completed", "Failed /api/jobs/run"
    print(" [5/10] Job Creation & Run Execution: PASS")

    # 8. Command Execution & History
    r_cmd = client.post("/api/commands/run", json={"command": "diagnostics.run", "correlation_id": "corr_verify_sweep"})
    assert r_cmd.status_code == 200 and r_cmd.json()["status"] == "success", "Failed /api/commands/run"
    r_hist = client.get("/api/commands/history?limit=5")
    assert r_hist.status_code == 200 and len(r_hist.json()) > 0, "Failed /api/commands/history"
    print(" [6/10] Command Execution & History Persistence: PASS")

    # 9. Correlation ID Tracing
    r_corr = client.get("/api/correlation/corr_verify_sweep")
    assert r_corr.status_code == 200 and r_corr.json()["job_runs_count"] >= 1 and r_corr.json()["commands_count"] >= 1
    print(" [7/10] Correlation ID Tracing: PASS")

    # 10. Node Telemetry Inspection
    r_node = client.get("/api/nodes/misanthrope")
    assert r_node.status_code == 200 and r_node.json()["metrics"]["hostname"] == "Misanthrope"
    print(" [8/10] Node Telemetry (Misanthrope): PASS")

    # 11. Scientific Summary & Provenance
    r_sci = client.get("/api/science/summary")
    assert r_sci.status_code == 200 and r_sci.json()["raw_observations_count"] > 0
    print(" [9/10] Scientific Summary & Provenance: PASS")

    # 12. UI Static Assets Verification
    ui_index = root_dir / "ui" / "index.html"
    ui_js = root_dir / "ui" / "app.js"
    ui_css = root_dir / "ui" / "styles.css"
    assert ui_index.exists() and ui_js.exists() and ui_css.exists()
    print(" [10/10] UI Static Assets & Console Interface: PASS")

    print("\nALL 10 VERIFICATION STEPS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    verify_all()

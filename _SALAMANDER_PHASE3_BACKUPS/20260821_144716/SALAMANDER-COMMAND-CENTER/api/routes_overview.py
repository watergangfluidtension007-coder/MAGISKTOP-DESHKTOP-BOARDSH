"""Operational overview aggregate endpoint for Salamander Command Center."""

from fastapi import APIRouter
from adapters.docker import DockerAdapter
from adapters.scientific_core import ScientificCoreAdapter
from adapters.system import SystemAdapter
from events.bus import event_bus
from monitoring.health_checker import health_checker
from registry.store import project_registry

router = APIRouter(prefix="/api/overview", tags=["Overview"])

system_adapter = SystemAdapter()
science_adapter = ScientificCoreAdapter()
docker_adapter = DockerAdapter()


@router.get("")
def get_operational_overview():
    """Aggregate high-level operational picture for the operator console."""
    health_rep = health_checker.check_all()
    projects = project_registry.get_all()
    collectors = science_adapter.get_collectors()
    pipelines = science_adapter.get_pipelines()
    discoveries = science_adapter.get_provenance_records()
    recent_events = event_bus.get_events(limit=15)
    sys_metrics = system_adapter.metrics()

    collectors_healthy = sum(1 for c in collectors if c.status.value in ["healthy", "online"])
    collectors_degraded = sum(1 for c in collectors if c.status.value == "degraded")
    collectors_failed = sum(1 for c in collectors if c.status.value in ["failed", "offline"])

    pipelines_running = sum(1 for p in pipelines if p.status.value in ["healthy", "online"])
    pipelines_failed = sum(1 for p in pipelines if p.status.value in ["failed", "offline"])

    return {
        "system": {
            "status": health_rep.host_status.value,
            "hostname": sys_metrics.get("hostname", "Unknown"),
            "cpu_percent": sys_metrics.get("cpu_percent", 0),
            "memory_percent": sys_metrics.get("memory_percent", 0),
            "disk_percent": sys_metrics.get("disk_percent", 0),
        },
        "scientific_core": {
            "status": health_rep.scientific_core_status.value,
            "path": str(science_adapter.core_path),
            "raw_count": science_adapter._count_files_in_dir("data/raw"),
            "processed_count": science_adapter._count_files_in_dir("data/processed"),
            "quarantine_count": science_adapter._count_files_in_dir("data/quarantine"),
            "exports_count": science_adapter._count_files_in_dir("data/exports"),
        },
        "docker": {
            "status": health_rep.docker_status.value,
        },
        "projects": {
            "discovered_total": len(projects),
            "items": [
                {
                    "name": p.name,
                    "type": p.project_type.value,
                    "role": p.role.value,
                    "language": p.technology.language,
                    "health": p.health.value,
                }
                for p in projects
            ]
        },
        "collectors": {
            "healthy": collectors_healthy,
            "degraded": collectors_degraded,
            "failed": collectors_failed,
            "total": len(collectors),
            "items": [c.model_dump() for c in collectors]
        },
        "pipelines": {
            "running": pipelines_running,
            "failed": pipelines_failed,
            "total": len(pipelines),
            "items": [p.model_dump() for p in pipelines]
        },
        "discoveries": {
            "recent_count": len(discoveries),
            "items": [d.model_dump() for d in discoveries]
        },
        "events": [e.model_dump() for e in recent_events]
    }

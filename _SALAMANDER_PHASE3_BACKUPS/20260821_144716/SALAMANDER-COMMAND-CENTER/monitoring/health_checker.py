"""Aggregate health check orchestrator with SQLite snapshot persistence."""

from typing import Dict, Any
from core.models import HealthState, SystemHealthReport
from adapters.system import SystemAdapter
from adapters.scientific_core import ScientificCoreAdapter
from adapters.docker import DockerAdapter
from adapters.linux_node import LinuxNodeAdapter
from db.repository import repo


class HealthChecker:
    """Evaluates the composite health state of all ecosystem subsystems."""

    def __init__(self):
        self._system_adapter = SystemAdapter()
        self._science_adapter = ScientificCoreAdapter()
        self._docker_adapter = DockerAdapter()
        self._linux_adapter = LinuxNodeAdapter()

    def check_all(self, persist_snapshot: bool = True) -> SystemHealthReport:
        """Perform unified health check sweep and optionally record snapshot."""
        host_health = self._system_adapter.health()
        sci_health = self._science_adapter.health()
        docker_health = self._docker_adapter.health()
        linux_health = self._linux_adapter.health()

        report = SystemHealthReport(
            command_center_status=HealthState.ONLINE,
            scientific_core_status=sci_health,
            docker_status=docker_health,
            host_status=host_health,
            details={
                "linux_node_status": linux_health.value,
                "scientific_core_accessible": sci_health == HealthState.ONLINE,
                "docker_daemon_active": docker_health == HealthState.ONLINE,
            }
        )

        if persist_snapshot:
            try:
                repo.save_health_snapshot("system", "host", host_health.value, self._system_adapter.metrics())
                repo.save_health_snapshot("science", "magisktop", sci_health.value, {"status": sci_health.value})
                repo.save_health_snapshot("nodes", "misanthrope", linux_health.value, {"status": linux_health.value})
            except Exception:
                pass

        return report

    def get_history(self, system: str = None, limit: int = 50):
        return repo.get_health_history(system=system, limit=limit)


health_checker = HealthChecker()

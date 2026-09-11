"""Docker daemon monitoring adapter."""

import subprocess
import shutil
from typing import Any, Dict, List
from adapters.base import BaseAdapter
from core.models import HealthState, ProjectCapabilities
from events.models import SalamanderEvent


class DockerAdapter(BaseAdapter):
    """Safely inspects Docker daemon availability without failing when inactive."""

    def __init__(self):
        super().__init__(name="docker")
        self._docker_path = shutil.which("docker")

    def discover(self) -> Dict[str, Any]:
        return {
            "name": "Docker Engine",
            "cli_installed": self._docker_path is not None,
            "cli_path": self._docker_path,
        }

    def health(self) -> HealthState:
        if not self._docker_path:
            return HealthState.OFFLINE
        try:
            res = subprocess.run(
                [self._docker_path, "info", "--format", "{{.ServerVersion}}"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if res.returncode == 0:
                return HealthState.ONLINE
            return HealthState.OFFLINE
        except Exception:
            return HealthState.OFFLINE

    def capabilities(self) -> ProjectCapabilities:
        return ProjectCapabilities(
            can_serve_api=False,
            can_serve_ui=False,
        )

    def metrics(self) -> Dict[str, Any]:
        h = self.health()
        if h == HealthState.ONLINE and self._docker_path:
            try:
                res = subprocess.run(
                    [self._docker_path, "ps", "-q"],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                running_containers = len(res.stdout.strip().splitlines()) if res.stdout.strip() else 0
                return {
                    "status": h.value,
                    "running_containers": running_containers,
                    "docker_installed": True,
                }
            except Exception:
                pass
        return {
            "status": h.value,
            "running_containers": 0,
            "docker_installed": self._docker_path is not None,
        }

    def commands(self) -> List[str]:
        return ["docker.status"]

    def events(self) -> List[SalamanderEvent]:
        return []

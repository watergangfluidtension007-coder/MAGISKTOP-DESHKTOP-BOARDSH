"""System adapter providing local host telemetry and health."""

import platform
import time
from typing import Any, Dict, List
import psutil

from adapters.base import BaseAdapter
from core.models import HealthState, ProjectCapabilities, SystemMetrics
from events.models import SalamanderEvent


class SystemAdapter(BaseAdapter):
    """Monitors local host computing infrastructure using psutil."""

    def __init__(self):
        super().__init__(name="local-host")

    def discover(self) -> Dict[str, Any]:
        return {
            "name": "Local Host System",
            "hostname": platform.node(),
            "os": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_count_physical": psutil.cpu_count(logical=False),
        }

    def health(self) -> HealthState:
        try:
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            if mem.percent > 95 or disk.percent > 95:
                return HealthState.DEGRADED
            return HealthState.ONLINE
        except Exception:
            return HealthState.DEGRADED

    def capabilities(self) -> ProjectCapabilities:
        return ProjectCapabilities(
            can_serve_api=True,
            can_serve_ui=True,
        )

    def metrics(self) -> Dict[str, Any]:
        try:
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            boot_time = psutil.boot_time()
            uptime = time.time() - boot_time
            
            system_metrics = SystemMetrics(
                hostname=platform.node(),
                platform=f"{platform.system()} {platform.release()}",
                cpu_percent=psutil.cpu_percent(interval=0.1),
                memory_total_gb=round(mem.total / (1024 ** 3), 2),
                memory_used_gb=round(mem.used / (1024 ** 3), 2),
                memory_percent=mem.percent,
                disk_total_gb=round(disk.total / (1024 ** 3), 2),
                disk_used_gb=round(disk.used / (1024 ** 3), 2),
                disk_percent=disk.percent,
                uptime_seconds=round(uptime, 1),
            )
            return system_metrics.model_dump()
        except Exception as e:
            return {"error": str(e)}

    def commands(self) -> List[str]:
        return ["system.health", "diagnostics.run"]

    def events(self) -> List[SalamanderEvent]:
        return []

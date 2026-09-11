"""System infrastructure endpoints for Salamander Command Center."""

from fastapi import APIRouter
from adapters.docker import DockerAdapter
from adapters.linux_node import LinuxNodeAdapter
from adapters.system import SystemAdapter

router = APIRouter(prefix="/api/systems", tags=["Systems"])

system_adapter = SystemAdapter()
docker_adapter = DockerAdapter()
linux_adapter = LinuxNodeAdapter()


@router.get("")
def get_systems():
    """Get all connected compute infrastructure systems."""
    return {
        "local_host": system_adapter.discover(),
        "docker_engine": docker_adapter.discover(),
        "telemetry_node": linux_adapter.discover(),
    }


@router.get("/metrics")
def get_system_metrics():
    """Get real-time host CPU, memory, and disk telemetry."""
    return system_adapter.metrics()


@router.get("/docker")
def get_docker_status():
    """Get Docker daemon status."""
    return docker_adapter.metrics()


@router.get("/node")
def get_node_status():
    """Get remote telemetry node status."""
    return linux_adapter.metrics()

"""Adapter introspection endpoints for Salamander Command Center."""

from typing import Dict, List, Any
from fastapi import APIRouter, HTTPException
from adapters.system import SystemAdapter
from adapters.scientific_core import ScientificCoreAdapter
from adapters.docker import DockerAdapter
from adapters.linux_node import LinuxNodeAdapter

router = APIRouter(prefix="/api/adapters", tags=["Adapters"])

ADAPTERS = {
    "system": SystemAdapter(),
    "scientific_core": ScientificCoreAdapter(),
    "docker": DockerAdapter(),
    "linux_node": LinuxNodeAdapter(),
}


@router.get("", response_model=List[Dict[str, Any]])
def list_adapters():
    """List all registered ecosystem adapters and their status."""
    results = []
    for key, adapter in ADAPTERS.items():
        results.append({
            "key": key,
            "name": adapter.name,
            "health": adapter.health().value,
            "capabilities": adapter.capabilities().model_dump(),
            "commands": adapter.commands(),
        })
    return results


@router.get("/{name}")
def get_adapter(name: str):
    """Get detailed discovery and telemetry for a specific adapter."""
    key = name.lower().replace("-", "_")
    if key not in ADAPTERS:
        raise HTTPException(status_code=404, detail=f"Adapter '{name}' not found.")
    adapter = ADAPTERS[key]
    return {
        "key": key,
        "name": adapter.name,
        "health": adapter.health().value,
        "discovery": adapter.discover(),
        "capabilities": adapter.capabilities().model_dump(),
        "metrics": adapter.metrics(),
        "commands": adapter.commands(),
    }

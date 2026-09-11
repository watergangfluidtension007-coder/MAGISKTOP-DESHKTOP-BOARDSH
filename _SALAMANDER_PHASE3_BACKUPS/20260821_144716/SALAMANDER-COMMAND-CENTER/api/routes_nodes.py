"""Remote telemetry node endpoints for Salamander Command Center."""

from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
from adapters.linux_node import LinuxNodeAdapter

router = APIRouter(prefix="/api/nodes", tags=["Nodes"])

linux_adapter = LinuxNodeAdapter()

NODES = {
    "misanthrope": linux_adapter,
    "kalicohms@misanthrope": linux_adapter,
}


@router.get("", response_model=List[Dict[str, Any]])
def list_nodes():
    """List all registered remote telemetry nodes."""
    return [
        {
            "node_id": linux_adapter.node_id,
            "hostname": "Misanthrope",
            "health": linux_adapter.health().value,
            "role": "environmental & space weather telemetry node",
            "active_components": len(linux_adapter._components),
        }
    ]


@router.get("/{name}")
def get_node(name: str):
    """Get operational telemetry for a specific remote node."""
    key = name.lower()
    if key not in NODES:
        raise HTTPException(status_code=404, detail=f"Node '{name}' not found.")
    adapter = NODES[key]
    return {
        "node_id": adapter.node_id,
        "health": adapter.health().value,
        "discovery": adapter.discover(),
        "metrics": adapter.metrics(),
    }

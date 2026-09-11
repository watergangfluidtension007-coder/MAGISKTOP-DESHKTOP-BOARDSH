"""Scientific Core endpoints for Salamander Command Center."""

from typing import List, Dict, Any
from fastapi import APIRouter
from adapters.scientific_core import ScientificCoreAdapter
from core.models import CollectorStatus, PipelineStatus, ProvenanceChain, ScientificCoreOverview, HealthState

router = APIRouter(prefix="/api/science", tags=["Science"])

science_adapter = ScientificCoreAdapter()


@router.get("/status", response_model=ScientificCoreOverview)
def get_science_overview():
    """Get scientific core data plane operational overview."""
    return science_adapter.metrics()


@router.get("/summary", response_model=Dict[str, Any])
def get_science_summary():
    """Get aggregated summary metrics for the scientific data plane."""
    return science_adapter.get_science_summary()


@router.get("/health")
def get_science_health():
    """Get scientific core health status."""
    return {
        "status": science_adapter.health().value,
        "path": str(science_adapter.core_path),
        "accessible": science_adapter.health() == HealthState.ONLINE,
    }


@router.get("/collectors", response_model=List[CollectorStatus])
def get_collectors():
    """List scientific and environmental observation collectors."""
    return science_adapter.get_collectors()


@router.get("/pipelines", response_model=List[PipelineStatus])
def get_pipelines():
    """List scientific processing and anomaly detection pipelines."""
    return science_adapter.get_pipelines()


@router.get("/provenance", response_model=List[ProvenanceChain])
def get_provenance():
    """Get scientific discoveries and their end-to-end provenance traces."""
    return science_adapter.get_provenance_records()

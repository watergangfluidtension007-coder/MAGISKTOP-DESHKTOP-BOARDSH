"""Health endpoints for Salamander Command Center."""

from typing import List, Optional
from fastapi import APIRouter, Query
from core.models import SystemHealthReport
from monitoring.health_checker import health_checker

router = APIRouter(prefix="/api/health", tags=["Health"])


@router.get("", response_model=SystemHealthReport)
def get_health():
    """Get composite health status of all ecosystem subsystems."""
    return health_checker.check_all(persist_snapshot=True)


@router.get("/history", response_model=List[dict])
def get_health_history(
    system: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200)
):
    """Retrieve historical health snapshots."""
    return health_checker.get_history(system=system, limit=limit)

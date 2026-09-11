"""Correlation trace endpoints for Salamander Command Center."""

from typing import Dict, Any
from fastapi import APIRouter
from db.repository import repo

router = APIRouter(prefix="/api/correlation", tags=["Correlation"])


@router.get("/{correlation_id}")
def get_correlation_trace(correlation_id: str) -> Dict[str, Any]:
    """Retrieve full end-to-end operational trace by correlation ID."""
    return repo.get_correlation_trace(correlation_id)

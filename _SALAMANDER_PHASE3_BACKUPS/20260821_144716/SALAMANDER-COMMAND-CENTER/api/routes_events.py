"""Event stream endpoints for Salamander Command Center."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from events.bus import event_bus
from events.models import EventSeverity, SalamanderEvent

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("", response_model=List[SalamanderEvent])
def list_events(
    limit: int = Query(50, ge=1, le=500),
    project: Optional[str] = None,
    severity: Optional[EventSeverity] = None,
    event_type: Optional[str] = None,
    correlation_id: Optional[str] = None,
):
    """Retrieve filtered recent events from the persistent event stream."""
    return event_bus.get_events(
        limit=limit,
        project=project,
        severity=severity,
        event_type=event_type,
        correlation_id=correlation_id,
    )


@router.get("/{event_id}", response_model=SalamanderEvent)
def get_event(event_id: str):
    """Retrieve single event by its ID."""
    evt = event_bus.get_event_by_id(event_id)
    if not evt:
        raise HTTPException(status_code=404, detail=f"Event '{event_id}' not found.")
    return evt

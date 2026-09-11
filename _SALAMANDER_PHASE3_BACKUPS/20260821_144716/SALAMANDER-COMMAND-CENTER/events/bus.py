"""Persistent Event bus and pub/sub system for Salamander Command Center."""

from collections import deque
from pathlib import Path
from typing import Callable, Deque, List, Optional
from core.config import settings
from db.repository import repo
from events.models import EventSeverity, EventStatus, SalamanderEvent


class EventBus:
    """Event bus with SQLite persistence, JSONL log, and topic filtering."""

    def __init__(self, max_history: int = 1000):
        self._history: Deque[SalamanderEvent] = deque(maxlen=max_history)
        self._subscribers: List[Callable[[SalamanderEvent], None]] = []
        self._log_path: Path = settings.events_log_file
        self._init_storage()

    def _init_storage(self) -> None:
        try:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            if not self._log_path.exists():
                self._log_path.touch()
        except Exception:
            pass

    def subscribe(self, callback: Callable[[SalamanderEvent], None]) -> None:
        """Register a subscriber callback for events."""
        if callback not in self._subscribers:
            self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[SalamanderEvent], None]) -> None:
        """Remove a subscriber callback."""
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    def publish(self, event: SalamanderEvent) -> SalamanderEvent:
        """Publish an event to the bus, persist to SQLite & JSONL, and notify subscribers."""
        self._history.appendleft(event)
        
        # 1. Persist to SQLite operational database
        try:
            repo.save_event(event)
        except Exception:
            pass

        # 2. Persist to disk (JSONL)
        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write(event.model_dump_json() + "\n")
        except Exception:
            pass

        # 3. Notify active subscribers
        for subscriber in self._subscribers:
            try:
                subscriber(event)
            except Exception:
                pass

        return event

    def emit(
        self,
        event_type: str,
        source: str = "command-center",
        project: str = "SALAMANDER-COMMAND-CENTER",
        severity: EventSeverity = EventSeverity.INFO,
        status: EventStatus = EventStatus.NEW,
        correlation_id: Optional[str] = None,
        payload: Optional[dict] = None
    ) -> SalamanderEvent:
        """Convenience method to construct and publish an event."""
        kwargs = {
            "event_type": event_type,
            "source": source,
            "project": project,
            "severity": severity,
            "status": status,
            "payload": payload or {}
        }
        if correlation_id:
            kwargs["correlation_id"] = correlation_id
            
        event = SalamanderEvent(**kwargs)
        return self.publish(event)

    def get_events(
        self,
        limit: int = 50,
        project: Optional[str] = None,
        severity: Optional[EventSeverity] = None,
        event_type: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> List[SalamanderEvent]:
        """Query persisted events with optional filtering."""
        try:
            db_events = repo.get_events(
                limit=limit,
                project=project,
                severity=severity.value if severity else None,
                event_type=event_type,
                correlation_id=correlation_id,
            )
            if db_events:
                return db_events
        except Exception:
            pass

        # Fallback to in-memory history if DB is temporarily uninitialized
        filtered = list(self._history)
        if project:
            filtered = [e for e in filtered if e.project.lower() == project.lower()]
        if severity:
            filtered = [e for e in filtered if e.severity == severity]
        if event_type:
            filtered = [e for e in filtered if event_type.lower() in e.event_type.lower()]
        if correlation_id:
            filtered = [e for e in filtered if e.correlation_id == correlation_id]
        return filtered[:limit]

    def get_event_by_id(self, event_id: str) -> Optional[SalamanderEvent]:
        """Retrieve a specific event by ID."""
        try:
            return repo.get_event_by_id(event_id)
        except Exception:
            for e in self._history:
                if e.event_id == event_id:
                    return e
            return None


# Global Event Bus Instance
event_bus = EventBus()

"""Tests for persisted event bus and event retrieval."""

import pytest
from events.bus import EventBus
from events.models import EventSeverity, SalamanderEvent
from db.repository import Repository


def test_event_persistence_to_sqlite(tmp_path):
    db_file = tmp_path / "test_events.db"
    repo = Repository(db_file=db_file)

    evt = SalamanderEvent(
        event_id="evt_persist_01",
        source="unit_test",
        project="TEST-PROJECT",
        event_type="collector.completed",
        severity=EventSeverity.INFO,
        correlation_id="corr_evt_01",
        payload={"count": 100}
    )
    repo.save_event(evt)

    retrieved = repo.get_event_by_id("evt_persist_01")
    assert retrieved is not None
    assert retrieved.event_id == "evt_persist_01"
    assert retrieved.project == "TEST-PROJECT"
    assert retrieved.payload["count"] == 100

    filtered = repo.get_events(project="TEST-PROJECT")
    assert len(filtered) == 1
    assert filtered[0].event_type == "collector.completed"


def test_event_bus_sqlite_integration():
    from events.bus import event_bus
    
    evt = event_bus.emit(
        event_type="pipeline.completed",
        project="MAGISKTOP-SCIENTIFIC-CORE",
        severity=EventSeverity.INFO,
        correlation_id="corr_bus_test",
        payload={"pipeline": "raw-validation", "items": 500}
    )

    persisted = event_bus.get_event_by_id(evt.event_id)
    assert persisted is not None
    assert persisted.event_type == "pipeline.completed"
    assert persisted.correlation_id == "corr_bus_test"

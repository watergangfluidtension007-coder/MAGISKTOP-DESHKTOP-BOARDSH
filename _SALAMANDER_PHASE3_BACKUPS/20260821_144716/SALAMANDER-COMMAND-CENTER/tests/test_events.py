"""Tests for event bus and normalization model."""

import pytest
from events.bus import EventBus
from events.models import EventSeverity, EventStatus, SalamanderEvent


def test_event_bus_publish_and_history():
    bus = EventBus(max_history=50)
    evt = bus.emit(
        event_type="test.event",
        project="TEST-PROJECT",
        severity=EventSeverity.INFO,
        payload={"key": "val"}
    )
    
    assert evt.event_id.startswith("evt_")
    assert evt.correlation_id.startswith("corr_")
    assert evt.project == "TEST-PROJECT"
    
    events = bus.get_events(limit=10, project="TEST-PROJECT")
    assert len(events) >= 1
    assert events[0].event_type == "test.event"


def test_event_bus_subscription():
    bus = EventBus(max_history=50)
    received = []
    
    def on_event(event: SalamanderEvent):
        received.append(event)
        
    bus.subscribe(on_event)
    bus.emit(event_type="subscriber.test", severity=EventSeverity.WARNING)
    
    assert len(received) == 1
    assert received[0].event_type == "subscriber.test"
    
    bus.unsubscribe(on_event)
    bus.emit(event_type="subscriber.test2")
    assert len(received) == 1

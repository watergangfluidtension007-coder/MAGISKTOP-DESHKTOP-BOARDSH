"""Tests for expanded Phase 2 adapters (Scientific Core & Linux Node)."""

import pytest
from adapters.scientific_core import ScientificCoreAdapter
from adapters.linux_node import LinuxNodeAdapter
from core.models import HealthState


def test_scientific_core_summary_and_bridge():
    adapter = ScientificCoreAdapter()
    summary = adapter.get_science_summary()

    assert summary["name"] == "MAGISKTOP-SCIENTIFIC-CORE"
    assert "collectors_count" in summary
    assert "pipelines_count" in summary
    assert "raw_observations_count" in summary
    assert "processed_records_count" in summary
    assert "quarantine_count" in summary
    assert "discoveries_count" in summary

    # Event bridge test
    evt = adapter.emit_scientific_event(
        event_type="dataset.validated",
        payload={"dataset": "space_weather_hourly", "records": 2100}
    )
    assert evt.source == "MAGISKTOP-SCIENTIFIC-CORE"
    assert evt.event_type == "dataset.validated"


def test_linux_node_expanded_telemetry():
    adapter = LinuxNodeAdapter()
    metrics = adapter.metrics()

    assert metrics["hostname"] == "Misanthrope"
    assert metrics["status"] == "online"
    assert "cpu" in metrics
    assert "usage_percent" in metrics["cpu"]
    assert "memory" in metrics
    assert "disk" in metrics
    assert "network" in metrics
    assert "services" in metrics
    assert "scientific_telemetry" in metrics

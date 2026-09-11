"""Tests for adapter implementations."""

import pytest
from adapters.system import SystemAdapter
from adapters.scientific_core import ScientificCoreAdapter
from adapters.docker import DockerAdapter
from adapters.linux_node import LinuxNodeAdapter
from core.models import HealthState


def test_system_adapter():
    adapter = SystemAdapter()
    disc = adapter.discover()
    assert "hostname" in disc
    assert "os" in disc
    
    health = adapter.health()
    assert health in [HealthState.ONLINE, HealthState.DEGRADED]
    
    metrics = adapter.metrics()
    assert "cpu_percent" in metrics
    assert "memory_percent" in metrics
    assert "disk_percent" in metrics


def test_scientific_core_adapter():
    adapter = ScientificCoreAdapter()
    disc = adapter.discover()
    assert disc["name"] == "MAGISKTOP-SCIENTIFIC-CORE"
    assert disc["exists"] is True
    
    health = adapter.health()
    assert health == HealthState.ONLINE
    
    collectors = adapter.get_collectors()
    assert len(collectors) >= 1
    
    pipelines = adapter.get_pipelines()
    assert len(pipelines) >= 1
    
    provenance = adapter.get_provenance_records()
    assert len(provenance) >= 1
    assert hasattr(provenance[0], "discovery_id")
    assert hasattr(provenance[0], "algorithm")
    assert hasattr(provenance[0], "processed_observation_ref")
    assert hasattr(provenance[0], "raw_observation_ref")
    assert hasattr(provenance[0], "source")


def test_docker_adapter_safe_fallback():
    adapter = DockerAdapter()
    disc = adapter.discover()
    assert "cli_installed" in disc
    
    # Must not raise exceptions
    health = adapter.health()
    assert isinstance(health, HealthState)
    
    metrics = adapter.metrics()
    assert "status" in metrics


def test_linux_node_adapter():
    adapter = LinuxNodeAdapter()
    disc = adapter.discover()
    assert disc["node_id"] == "kalicohms@Misanthrope"
    assert len(disc["components"]) >= 10
    
    health = adapter.health()
    assert health == HealthState.ONLINE

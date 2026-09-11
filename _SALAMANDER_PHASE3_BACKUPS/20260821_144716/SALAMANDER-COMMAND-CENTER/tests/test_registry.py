"""Tests for Project Registry store and indexing."""

import pytest
from registry.store import ProjectRegistry
from core.models import ProjectRecord, ProjectType, ProjectRole


def test_registry_refresh_and_get_all():
    reg = ProjectRegistry()
    projects = reg.refresh()
    assert len(projects) >= 2
    
    all_projs = reg.get_all()
    assert len(all_projs) == len(projects)


def test_registry_get_by_name():
    reg = ProjectRegistry()
    reg.refresh()
    
    magisktop = reg.get_by_name("MAGISKTOP-SCIENTIFIC-CORE")
    assert magisktop is not None
    assert magisktop.project_type == ProjectType.SCIENTIFIC
    
    # Case insensitive lookup
    magisktop_lower = reg.get_by_name("magisktop-scientific-core")
    assert magisktop_lower is not None
    assert magisktop_lower.name == "MAGISKTOP-SCIENTIFIC-CORE"


def test_registry_summary():
    reg = ProjectRegistry()
    summary = reg.summary()
    
    assert "total" in summary
    assert "scientific" in summary
    assert "control_plane" in summary
    assert summary["total"] >= 2


def test_registry_manual_registration():
    reg = ProjectRegistry()
    virtual_record = ProjectRecord(
        id="proj_virtual_telemetry",
        name="EARTH-TELEMETRY-NODE",
        path="virtual://telemetry/node1",
        project_type=ProjectType.TELEMETRY,
        role=ProjectRole.ENVIRONMENTAL_COLLECTION,
        description="Virtual environmental telemetry stream"
    )
    reg.register_manual(virtual_record)
    
    found = reg.get_by_name("EARTH-TELEMETRY-NODE")
    assert found is not None
    assert found.project_type == ProjectType.TELEMETRY

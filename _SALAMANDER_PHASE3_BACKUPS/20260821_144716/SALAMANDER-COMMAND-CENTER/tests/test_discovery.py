"""Tests for ecosystem scanner and project discovery."""

import pytest
from pathlib import Path
from registry.scanner import EcosystemScanner
from core.models import ProjectType, ProjectRole


def test_scanner_discovers_projects():
    scanner = EcosystemScanner()
    projects = scanner.scan_all()
    
    assert len(projects) >= 2
    names = [p.name for p in projects]
    assert "MAGISKTOP-SCIENTIFIC-CORE" in names
    assert "SALAMANDER-COMMAND-CENTER" in names or "sonic-forge" in names


def test_scanner_classifies_scientific_core():
    scanner = EcosystemScanner()
    record = scanner.inspect_project(Path(r"C:\Users\KALIC\projects\MAGISKTOP-SCIENTIFIC-CORE"))
    
    assert record is not None
    assert record.name == "MAGISKTOP-SCIENTIFIC-CORE"
    assert record.project_type == ProjectType.SCIENTIFIC
    assert record.role == ProjectRole.SCIENTIFIC_DATA_PLANE
    assert record.capabilities.can_collect is True
    assert record.capabilities.can_process is True
    assert record.capabilities.can_discover is True


def test_scanner_classifies_command_center():
    scanner = EcosystemScanner()
    record = scanner.inspect_project(Path(r"C:\Users\KALIC\projects\SALAMANDER-COMMAND-CENTER"))
    
    assert record is not None
    assert record.name == "SALAMANDER-COMMAND-CENTER"
    assert record.project_type == ProjectType.CONTROL_PLANE
    assert record.role == ProjectRole.ORCHESTRATION_OBSERVABILITY
    assert record.capabilities.can_serve_api is True
    assert record.capabilities.can_serve_ui is True


def test_scanner_handles_invalid_directory(tmp_path):
    scanner = EcosystemScanner(root_path=tmp_path)
    # Non-existent sub-dir
    record = scanner.inspect_project(tmp_path / "non_existent_proj")
    assert record is None

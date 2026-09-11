"""Tests for security boundary enforcement and credential protection."""

import pytest
from pathlib import Path
from core.security import is_path_safe_to_scan, assert_safe_path, sanitize_metadata_dict, SecurityBoundaryViolation


def test_forbidden_directories_blocked():
    forbidden_paths = [
        r"C:\Users\KALIC\.ssh",
        r"C:\Users\KALIC\.aws",
        r"C:\Users\KALIC\.azure",
        r"C:\Users\KALIC\.gemini",
        r"C:\Users\KALIC\.docker",
        r"C:\Users\KALIC\AppData\Local",
        r"C:\Users\KALIC\projects\.ssh\id_rsa",
    ]
    
    for path in forbidden_paths:
        assert is_path_safe_to_scan(path) is False
        with pytest.raises(SecurityBoundaryViolation):
            assert_safe_path(path)


def test_forbidden_secret_files_blocked():
    secret_files = [
        r"C:\Users\KALIC\projects\app\.env",
        r"C:\Users\KALIC\projects\app\.env.local",
        r"C:\Users\KALIC\projects\app\secrets.json",
        r"C:\Users\KALIC\projects\app\server.key",
        r"C:\Users\KALIC\projects\app\id_rsa",
        r"C:\Users\KALIC\projects\app\credentials",
    ]
    
    for path in secret_files:
        assert is_path_safe_to_scan(path) is False
        with pytest.raises(SecurityBoundaryViolation):
            assert_safe_path(path)


def test_valid_project_paths_allowed():
    valid_paths = [
        r"C:\Users\KALIC\projects\MAGISKTOP-SCIENTIFIC-CORE",
        r"C:\Users\KALIC\projects\SALAMANDER-COMMAND-CENTER",
        r"C:\Users\KALIC\projects\sonic-forge",
    ]
    
    for path in valid_paths:
        assert is_path_safe_to_scan(path) is True
        assert_safe_path(path)


def test_metadata_sanitizer():
    dirty_dict = {
        "project_name": "Test Project",
        "api_key": "sk-secret-12345",
        "db_password": "supersecretpassword",
        "nested": {
            "token": "bearer-token-val",
            "safe_field": "hello world"
        }
    }
    
    sanitized = sanitize_metadata_dict(dirty_dict)
    assert sanitized["project_name"] == "Test Project"
    assert sanitized["api_key"] == "[REDACTED]"
    assert sanitized["db_password"] == "[REDACTED]"
    assert sanitized["nested"]["token"] == "[REDACTED]"
    assert sanitized["nested"]["safe_field"] == "hello world"

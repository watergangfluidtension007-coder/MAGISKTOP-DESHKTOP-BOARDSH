"""Security guards and credential boundary enforcement."""

import fnmatch
from pathlib import Path
from typing import Union
from core.config import settings


class SecurityBoundaryViolation(Exception):
    """Raised when a boundary rule or credential protection rule is violated."""
    pass


def is_path_safe_to_scan(target_path: Union[str, Path]) -> bool:
    """
    Check if a path is strictly safe to inspect.
    Returns False if the path touches forbidden directories or secret files.
    """
    path_obj = Path(target_path).resolve()
    path_str = str(path_obj)
    
    # Check forbidden directory tokens in path parts
    for part in path_obj.parts:
        if part in settings.forbidden_directories:
            return False
            
    # Check forbidden file patterns
    file_name = path_obj.name
    for pattern in settings.forbidden_file_patterns:
        if fnmatch.fnmatch(file_name, pattern):
            return False
            
    return True


def assert_safe_path(target_path: Union[str, Path]) -> Path:
    """
    Assert that the path does not violate security boundaries.
    Raises SecurityBoundaryViolation if forbidden.
    """
    path_obj = Path(target_path).resolve()
    
    if not is_path_safe_to_scan(path_obj):
        raise SecurityBoundaryViolation(f"Access to path '{path_obj}' is blocked by security policy.")
        
    return path_obj


def sanitize_metadata_dict(data: dict) -> dict:
    """
    Recursively sanitize dictionaries to ensure no secret keys or passwords leak.
    """
    sanitized = {}
    sensitive_keys = {
        "password", "secret", "token", "api_key", "apikey", "private_key",
        "access_token", "auth_token", "jwt", "credential", "ssh_key"
    }
    
    for k, v in data.items():
        lower_k = str(k).lower()
        if any(secret_term in lower_k for secret_term in sensitive_keys):
            sanitized[k] = "[REDACTED]"
        elif isinstance(v, dict):
            sanitized[k] = sanitize_metadata_dict(v)
        elif isinstance(v, list):
            sanitized[k] = [sanitize_metadata_dict(item) if isinstance(item, dict) else item for item in v]
        else:
            sanitized[k] = v
            
    return sanitized

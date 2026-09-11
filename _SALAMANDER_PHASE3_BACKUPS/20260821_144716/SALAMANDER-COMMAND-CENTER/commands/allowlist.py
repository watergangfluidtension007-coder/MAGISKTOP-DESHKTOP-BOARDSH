"""Allowlist definitions for Salamander Command Center commands."""

from typing import Callable, Dict, List
from pydantic import BaseModel


class AllowlistedCommand(BaseModel):
    command_id: str
    description: str
    category: str
    is_safe_read_only: bool = True


ALLOWLISTED_COMMANDS: Dict[str, AllowlistedCommand] = {
    "system.health": AllowlistedCommand(
        command_id="system.health",
        description="Check host computing resource metrics (CPU, RAM, Disk, Uptime)",
        category="system",
        is_safe_read_only=True,
    ),
    "project.health": AllowlistedCommand(
        command_id="project.health",
        description="Check health and status across all registered ecosystem projects",
        category="projects",
        is_safe_read_only=True,
    ),
    "collector.status": AllowlistedCommand(
        command_id="collector.status",
        description="Inspect health and stream status of scientific and environmental data collectors",
        category="science",
        is_safe_read_only=True,
    ),
    "pipeline.status": AllowlistedCommand(
        command_id="pipeline.status",
        description="Inspect status of scientific processing and anomaly detection pipelines",
        category="science",
        is_safe_read_only=True,
    ),
    "discovery.status": AllowlistedCommand(
        command_id="discovery.status",
        description="Inspect scientific discoveries and provenance chain audit traces",
        category="science",
        is_safe_read_only=True,
    ),
    "docker.status": AllowlistedCommand(
        command_id="docker.status",
        description="Inspect Docker container daemon status and running instances safely",
        category="system",
        is_safe_read_only=True,
    ),
    "diagnostics.run": AllowlistedCommand(
        command_id="diagnostics.run",
        description="Run non-destructive end-to-end operational diagnostic sweep",
        category="diagnostics",
        is_safe_read_only=True,
    ),
    "ecosystem.scan": AllowlistedCommand(
        command_id="ecosystem.scan",
        description="Trigger safe read-only discovery scan across ecosystem projects",
        category="projects",
        is_safe_read_only=True,
    ),
}

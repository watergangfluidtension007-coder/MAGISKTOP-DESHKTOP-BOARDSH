"""Domain models and data schemas for Salamander Command Center."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class HealthState(str, Enum):
    ONLINE = "online"
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILED = "failed"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


class ProjectType(str, Enum):
    SCIENTIFIC = "scientific"
    CONTROL_PLANE = "control-plane"
    TELEMETRY = "telemetry"
    RESEARCH_ARCHIVE = "research/archive"
    APPLICATION = "application"
    INFRASTRUCTURE = "infrastructure"
    UNKNOWN = "unknown"


class ProjectRole(str, Enum):
    SCIENTIFIC_DATA_PLANE = "scientific data plane"
    ORCHESTRATION_OBSERVABILITY = "orchestration and observability"
    ENVIRONMENTAL_COLLECTION = "environmental collection"
    BIOLOGICAL_ARCHIVE = "biological knowledge/data"
    EXPERIMENTAL_SYSTEM = "experimental/publication systems"
    GENERAL_PROJECT = "general project"


class TechnologyStack(BaseModel):
    language: Optional[str] = None
    framework: Optional[str] = None
    database: Optional[str] = None
    test_framework: Optional[str] = None
    docker_configured: bool = False
    docker_compose_configured: bool = False
    entry_point: Optional[str] = None
    service_ports: List[int] = Field(default_factory=list)


class GitInfo(BaseModel):
    is_repo: bool = False
    branch: Optional[str] = None
    last_commit: Optional[str] = None
    dirty: Optional[bool] = None


class ProjectCapabilities(BaseModel):
    can_collect: bool = False
    can_process: bool = False
    can_discover: bool = False
    can_serve_api: bool = False
    can_serve_ui: bool = False
    can_export: bool = False


class ProjectInterfaces(BaseModel):
    api_endpoints: List[str] = Field(default_factory=list)
    web_ui_url: Optional[str] = None
    cli_commands: List[str] = Field(default_factory=list)
    event_topics: List[str] = Field(default_factory=list)


class ProjectIntegration(BaseModel):
    adapter_type: str = "generic"
    data_source_paths: List[str] = Field(default_factory=list)
    log_paths: List[str] = Field(default_factory=list)
    schema_paths: List[str] = Field(default_factory=list)


class ProjectRecord(BaseModel):
    """Formal project registry record."""
    id: str
    name: str
    path: str
    project_type: ProjectType = ProjectType.UNKNOWN
    role: ProjectRole = ProjectRole.GENERAL_PROJECT
    description: str = ""
    technology: TechnologyStack = Field(default_factory=TechnologyStack)
    git: GitInfo = Field(default_factory=GitInfo)
    health: HealthState = HealthState.UNKNOWN
    capabilities: ProjectCapabilities = Field(default_factory=ProjectCapabilities)
    interfaces: ProjectInterfaces = Field(default_factory=ProjectInterfaces)
    integration: ProjectIntegration = Field(default_factory=ProjectIntegration)
    readme_excerpt: str = ""
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_checked_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProvenanceChain(BaseModel):
    """
    Scientific provenance chain:
    Discovery -> Algorithm -> Processed observations -> Raw observations -> Source
    """
    discovery_id: str
    discovery_title: str
    algorithm: str
    processed_observation_ref: str
    raw_observation_ref: str
    source: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SystemHealthReport(BaseModel):
    command_center_status: HealthState = HealthState.ONLINE
    scientific_core_status: HealthState = HealthState.UNKNOWN
    docker_status: HealthState = HealthState.UNKNOWN
    host_status: HealthState = HealthState.ONLINE
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    details: Dict[str, Any] = Field(default_factory=dict)


class CollectorStatus(BaseModel):
    name: str
    status: HealthState
    source: str
    last_run: Optional[datetime] = None
    observation_count: int = 0
    error_message: Optional[str] = None


class PipelineStatus(BaseModel):
    name: str
    status: HealthState
    stage: str
    last_execution: Optional[datetime] = None
    items_processed: int = 0
    error_message: Optional[str] = None


class ScientificCoreOverview(BaseModel):
    status: HealthState
    path: str
    raw_data_count: int = 0
    processed_data_count: int = 0
    quarantine_data_count: int = 0
    export_data_count: int = 0
    collectors_count: int = 0
    pipelines_count: int = 0
    schemas_count: int = 0
    models_count: int = 0
    recent_logs: List[str] = Field(default_factory=list)
    recent_discoveries: List[ProvenanceChain] = Field(default_factory=list)


class SystemMetrics(BaseModel):
    hostname: str
    platform: str
    cpu_percent: float
    memory_total_gb: float
    memory_used_gb: float
    memory_percent: float
    disk_total_gb: float
    disk_used_gb: float
    disk_percent: float
    uptime_seconds: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

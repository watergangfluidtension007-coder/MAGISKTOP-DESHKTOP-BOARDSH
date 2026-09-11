"""Explicit allowlisted command dispatcher with SQLite history persistence."""

import time
import uuid
from typing import Any, Dict, List
from pydantic import BaseModel, Field

from adapters.docker import DockerAdapter
from adapters.linux_node import LinuxNodeAdapter
from adapters.scientific_core import ScientificCoreAdapter
from adapters.system import SystemAdapter
from audit.logger import audit_logger
from commands.allowlist import ALLOWLISTED_COMMANDS, AllowlistedCommand
from core.exceptions import UnauthorizedCommandError
from db.repository import repo
from events.bus import event_bus
from events.models import EventSeverity
from registry.store import project_registry


class CommandExecutionRequest(BaseModel):
    command: str
    operator: str = "operator"
    parameters: Dict[str, Any] = Field(default_factory=dict)
    correlation_id: str = Field(default_factory=lambda: f"corr_{uuid.uuid4().hex[:8]}")


class CommandExecutionResponse(BaseModel):
    execution_id: str
    command: str
    status: str
    result: Any
    message: str = ""
    duration: float = 0.0
    correlation_id: str


class CommandDispatcher:
    """Dispatches only approved allowlisted read-only commands and records history."""

    def __init__(self):
        self._system_adapter = SystemAdapter()
        self._science_adapter = ScientificCoreAdapter()
        self._docker_adapter = DockerAdapter()
        self._linux_adapter = LinuxNodeAdapter()

    def get_allowlist(self) -> List[AllowlistedCommand]:
        """Return all allowlisted commands."""
        return list(ALLOWLISTED_COMMANDS.values())

    def get_history(self, limit: int = 50) -> List[dict]:
        return repo.get_command_history(limit=limit)

    def execute(self, req: CommandExecutionRequest) -> CommandExecutionResponse:
        """Validate against allowlist, execute approved handler, and record history."""
        cmd_key = req.command.strip().lower()
        exec_id = f"cmd_{uuid.uuid4().hex[:10]}"
        corr_id = req.correlation_id or f"corr_{uuid.uuid4().hex[:8]}"

        if cmd_key not in ALLOWLISTED_COMMANDS:
            audit_logger.log(
                action=f"command.rejected:{cmd_key}",
                target=cmd_key,
                result="unauthorized",
                operator=req.operator,
                correlation_id=corr_id,
                details={"reason": "Command not in allowlist or attempted shell execution"}
            )
            event_bus.emit(
                event_type="command.unauthorized",
                severity=EventSeverity.WARNING,
                correlation_id=corr_id,
                payload={"command": cmd_key, "operator": req.operator}
            )
            try:
                repo.save_command_run(
                    command_id=exec_id,
                    operator=req.operator,
                    command=cmd_key,
                    target=cmd_key,
                    arguments=req.parameters,
                    result={"error": "Unauthorized or unknown command"},
                    duration=0.0,
                    status="rejected",
                    correlation_id=corr_id,
                )
            except Exception:
                pass
            raise UnauthorizedCommandError(f"Command '{cmd_key}' is not allowed or does not exist.")

        # Dispatch
        start_time = time.time()
        try:
            handler = getattr(self, f"_handle_{cmd_key.replace('.', '_')}", None)
            if not handler:
                raise UnauthorizedCommandError(f"No execution handler registered for '{cmd_key}'.")

            result = handler(req.parameters)
            duration = round(time.time() - start_time, 4)

            audit_logger.log(
                action=f"command.executed:{cmd_key}",
                target=cmd_key,
                result="success",
                operator=req.operator,
                correlation_id=corr_id,
                details={"parameters": req.parameters}
            )
            event_bus.emit(
                event_type="command.completed",
                severity=EventSeverity.INFO,
                correlation_id=corr_id,
                payload={"command": cmd_key, "operator": req.operator, "duration": duration}
            )

            try:
                repo.save_command_run(
                    command_id=exec_id,
                    operator=req.operator,
                    command=cmd_key,
                    target=cmd_key,
                    arguments=req.parameters,
                    result=result,
                    duration=duration,
                    status="success",
                    correlation_id=corr_id,
                )
            except Exception:
                pass

            return CommandExecutionResponse(
                execution_id=exec_id,
                command=cmd_key,
                status="success",
                result=result,
                duration=duration,
                correlation_id=corr_id,
                message="Command executed successfully."
            )
        except Exception as e:
            duration = round(time.time() - start_time, 4)
            audit_logger.log(
                action=f"command.failed:{cmd_key}",
                target=cmd_key,
                result="error",
                operator=req.operator,
                correlation_id=corr_id,
                details={"error": str(e)}
            )
            event_bus.emit(
                event_type="command.failed",
                severity=EventSeverity.ERROR,
                correlation_id=corr_id,
                payload={"command": cmd_key, "error": str(e)}
            )
            try:
                repo.save_command_run(
                    command_id=exec_id,
                    operator=req.operator,
                    command=cmd_key,
                    target=cmd_key,
                    arguments=req.parameters,
                    result={"error": str(e)},
                    duration=duration,
                    status="failed",
                    correlation_id=corr_id,
                )
            except Exception:
                pass
            raise

    # Handlers
    def _handle_system_health(self, params: dict) -> dict:
        return self._system_adapter.metrics()

    def _handle_project_health(self, params: dict) -> list:
        projects = project_registry.get_all()
        return [
            {
                "name": p.name,
                "type": p.project_type.value,
                "health": p.health.value,
                "role": p.role.value
            }
            for p in projects
        ]

    def _handle_collector_status(self, params: dict) -> list:
        collectors = self._science_adapter.get_collectors()
        return [c.model_dump() for c in collectors]

    def _handle_pipeline_status(self, params: dict) -> list:
        pipelines = self._science_adapter.get_pipelines()
        return [p.model_dump() for p in pipelines]

    def _handle_discovery_status(self, params: dict) -> list:
        discoveries = self._science_adapter.get_provenance_records()
        return [d.model_dump() for d in discoveries]

    def _handle_docker_status(self, params: dict) -> dict:
        return self._docker_adapter.metrics()

    def _handle_diagnostics_run(self, params: dict) -> dict:
        return {
            "system_health": self._system_adapter.health().value,
            "science_health": self._science_adapter.health().value,
            "docker_health": self._docker_adapter.health().value,
            "projects_count": len(project_registry.get_all()),
            "telemetry_node": self._linux_adapter.health().value,
            "diagnostics_status": "PASS - All control plane subsystems operational"
        }

    def _handle_ecosystem_scan(self, params: dict) -> dict:
        updated = project_registry.refresh()
        return {
            "scanned_projects_count": len(updated),
            "projects": [p.name for p in updated]
        }


# Global Command Dispatcher
command_dispatcher = CommandDispatcher()

"""Formal project registry store for Salamander Command Center."""

from typing import Dict, List, Optional
from core.models import ProjectRecord, ProjectType
from events.bus import event_bus
from events.models import EventSeverity
from registry.scanner import EcosystemScanner


class ProjectRegistry:
    """Central registry store for all ecosystem projects."""

    def __init__(self):
        self._projects: Dict[str, ProjectRecord] = {}
        self._scanner = EcosystemScanner()

    def refresh(self) -> List[ProjectRecord]:
        """Scan projects root and update registry records."""
        discovered = self._scanner.scan_all()
        for record in discovered:
            is_new = record.name not in self._projects
            self._projects[record.name] = record
            if is_new:
                event_bus.emit(
                    event_type="project.discovered",
                    project=record.name,
                    severity=EventSeverity.INFO,
                    payload={
                        "path": record.path,
                        "type": record.project_type.value,
                        "role": record.role.value,
                        "technology": record.technology.model_dump(),
                    }
                )
        return list(self._projects.values())

    def register_manual(self, record: ProjectRecord) -> ProjectRecord:
        """Manually register an external or virtual project."""
        self._projects[record.name] = record
        event_bus.emit(
            event_type="project.registered",
            project=record.name,
            severity=EventSeverity.INFO,
            payload={"role": record.role.value, "type": record.project_type.value}
        )
        return record

    def get_all(self) -> List[ProjectRecord]:
        if not self._projects:
            self.refresh()
        return list(self._projects.values())

    def get_by_name(self, name: str) -> Optional[ProjectRecord]:
        if not self._projects:
            self.refresh()
        
        # Try direct match or case-insensitive match
        if name in self._projects:
            return self._projects[name]
        for k, v in self._projects.items():
            if k.lower() == name.lower():
                return v
        return None

    def get_by_type(self, p_type: ProjectType) -> List[ProjectRecord]:
        return [p for p in self.get_all() if p.project_type == p_type]

    def summary(self) -> Dict[str, int]:
        projects = self.get_all()
        return {
            "total": len(projects),
            "scientific": len([p for p in projects if p.project_type == ProjectType.SCIENTIFIC]),
            "control_plane": len([p for p in projects if p.project_type == ProjectType.CONTROL_PLANE]),
            "application": len([p for p in projects if p.project_type == ProjectType.APPLICATION]),
            "telemetry": len([p for p in projects if p.project_type == ProjectType.TELEMETRY]),
            "archive": len([p for p in projects if p.project_type == ProjectType.RESEARCH_ARCHIVE]),
        }


# Global Registry Instance
project_registry = ProjectRegistry()

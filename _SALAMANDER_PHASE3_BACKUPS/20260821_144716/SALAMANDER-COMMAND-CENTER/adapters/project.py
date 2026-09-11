"""Generic project adapter for discovered ecosystem projects."""

from typing import Any, Dict, List
from adapters.base import BaseAdapter
from core.models import HealthState, ProjectCapabilities, ProjectRecord
from events.models import SalamanderEvent


class ProjectAdapter(BaseAdapter):
    """Wraps a discovered ProjectRecord into an operational adapter."""

    def __init__(self, record: ProjectRecord):
        super().__init__(name=record.name)
        self.record = record

    def discover(self) -> Dict[str, Any]:
        return self.record.model_dump()

    def health(self) -> HealthState:
        return self.record.health

    def capabilities(self) -> ProjectCapabilities:
        return self.record.capabilities

    def metrics(self) -> Dict[str, Any]:
        return {
            "name": self.record.name,
            "path": self.record.path,
            "project_type": self.record.project_type.value,
            "role": self.record.role.value,
            "git": self.record.git.model_dump(),
            "technology": self.record.technology.model_dump(),
        }

    def commands(self) -> List[str]:
        return ["project.health"]

    def events(self) -> List[SalamanderEvent]:
        return []

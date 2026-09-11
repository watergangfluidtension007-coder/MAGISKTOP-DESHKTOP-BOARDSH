"""Base Adapter interface for Salamander Command Center."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
from core.models import HealthState, ProjectCapabilities
from events.models import SalamanderEvent


class BaseAdapter(ABC):
    """
    Standardized adapter contract:
    Adapter
    ├── discover()
    ├── health()
    ├── capabilities()
    ├── metrics()
    ├── commands()
    └── events()
    """

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def discover(self) -> Dict[str, Any]:
        """Perform discovery and return static / metadata information."""
        pass

    @abstractmethod
    def health(self) -> HealthState:
        """Evaluate and return current health state."""
        pass

    @abstractmethod
    def capabilities(self) -> ProjectCapabilities:
        """Return supported capabilities."""
        pass

    @abstractmethod
    def metrics(self) -> Dict[str, Any]:
        """Collect and return real-time operational telemetry."""
        pass

    @abstractmethod
    def commands(self) -> List[str]:
        """Return list of safe allowlisted command identifiers supported."""
        pass

    @abstractmethod
    def events(self) -> List[SalamanderEvent]:
        """Return recent adapter events."""
        pass

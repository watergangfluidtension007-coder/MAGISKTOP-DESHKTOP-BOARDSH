"""Safe read-only ecosystem project scanner and classifier."""

import os
from pathlib import Path
from typing import Dict, List, Optional
import json

from core.config import settings
from core.models import (
    GitInfo,
    HealthState,
    ProjectCapabilities,
    ProjectInterfaces,
    ProjectIntegration,
    ProjectRecord,
    ProjectRole,
    ProjectType,
    TechnologyStack,
)
from core.security import is_path_safe_to_scan, sanitize_metadata_dict


class EcosystemScanner:
    """
    Safely inspects project directories to extract non-sensitive metadata,
    tech stacks, architecture patterns, and classification evidence.
    """

    def __init__(self, root_path: Path = settings.projects_root):
        self.root_path = Path(root_path)

    def scan_all(self) -> List[ProjectRecord]:
        """Scan the projects root directory and return discovered project records."""
        if not self.root_path.exists() or not self.root_path.is_dir():
            return []

        records = []
        for entry in self.root_path.iterdir():
            if entry.is_dir() and is_path_safe_to_scan(entry):
                try:
                    record = self.inspect_project(entry)
                    if record:
                        records.append(record)
                except Exception:
                    # Never crash during discovery of an individual project
                    pass

        return records

    def inspect_project(self, project_path: Path) -> Optional[ProjectRecord]:
        """Inspect a single project directory in a strictly read-only manner."""
        if not project_path.exists() or not project_path.is_dir():
            return None

        if not is_path_safe_to_scan(project_path):
            return None

        name = project_path.name
        tech_stack = self._detect_tech_stack(project_path)
        git_info = self._detect_git(project_path)
        readme = self._read_readme_excerpt(project_path)
        p_type, p_role = self._classify_project(name, project_path, tech_stack, readme)
        caps = self._detect_capabilities(project_path, p_type, tech_stack)
        interfaces = self._detect_interfaces(project_path, tech_stack)
        integration = self._detect_integration(project_path, p_type)

        return ProjectRecord(
            id=f"proj_{name.lower().replace('-', '_')}",
            name=name,
            path=str(project_path),
            project_type=p_type,
            role=p_role,
            description=readme.split("\n")[0] if readme else f"{name} system",
            technology=tech_stack,
            git=git_info,
            health=HealthState.ONLINE if (project_path.exists()) else HealthState.OFFLINE,
            capabilities=caps,
            interfaces=interfaces,
            integration=integration,
            readme_excerpt=readme[:1000],
        )

    def _detect_tech_stack(self, p: Path) -> TechnologyStack:
        tech = TechnologyStack()
        
        # Check files/dirs
        py_files = list(p.glob("*.py")) + list((p / "api").glob("*.py")) + list((p / "core").glob("*.py")) if (p / "api").exists() or (p / "core").exists() else list(p.glob("*.py"))
        js_files = list(p.glob("*.js")) + list((p / "api").glob("*.js")) + list((p / "frontend").glob("*")) if (p / "api").exists() or (p / "frontend").exists() else list(p.glob("*.js"))
        has_js = (p / "package.json").exists() or (p / "frontend").exists() or len(js_files) > 0
        has_py = len(py_files) > 0 or (p / "requirements.txt").exists() or (p / "pyproject.toml").exists()
        has_sql = (p / "database").exists() or any(p.glob("*.sql"))

        if has_py and not (has_js and len(py_files) == 0):
            tech.language = "Python"
            if (p / "api").exists() and any((p / "api").glob("*.py")):
                tech.framework = "FastAPI / Starlette"
            elif (p / "streamlit").exists():
                tech.framework = "Streamlit"
        elif has_js:
            tech.language = "JavaScript / TypeScript"
            if (p / "frontend" / "src" / "App.jsx").exists() or (p / "frontend" / "package.json").exists():
                tech.framework = "React / Vite / Node.js"
            else:
                tech.framework = "Node.js / Express"

        if (p / "docker-compose.yml").exists() or (p / "docker-compose.yaml").exists():
            tech.docker_compose_configured = True
        if (p / "Dockerfile").exists():
            tech.docker_configured = True

        if (p / "database" / "schema.sql").exists() or has_sql:
            tech.database = "SQL / SQLite / PostgreSQL"

        if (p / "tests").exists():
            tech.test_framework = "pytest" if tech.language == "Python" else "jest/vitest"

        # Detect entry points
        if (p / "api" / "server.js").exists():
            tech.entry_point = "api/server.js"
        elif (p / "main.py").exists():
            tech.entry_point = "main.py"
        elif (p / "api" / "server.py").exists():
            tech.entry_point = "api/server.py"

        return tech

    def _detect_git(self, p: Path) -> GitInfo:
        git_dir = p / ".git"
        if not git_dir.exists():
            return GitInfo(is_repo=False)
        
        head_file = git_dir / "HEAD"
        branch = None
        if head_file.exists():
            try:
                head_content = head_file.read_text(encoding="utf-8").strip()
                if head_content.startswith("ref: refs/heads/"):
                    branch = head_content.replace("ref: refs/heads/", "")
                else:
                    branch = head_content[:8]
            except Exception:
                pass

        return GitInfo(
            is_repo=True,
            branch=branch or "main",
        )

    def _read_readme_excerpt(self, p: Path) -> str:
        for fname in ["README.md", "README.txt", "readme.md"]:
            rf = p / fname
            if rf.exists() and is_path_safe_to_scan(rf):
                try:
                    return rf.read_text(encoding="utf-8").strip()
                except Exception:
                    pass
        return ""

    def _classify_project(self, name: str, path: Path, tech: TechnologyStack, readme: str) -> tuple[ProjectType, ProjectRole]:
        upper_name = name.upper()
        if "SCIENTIFIC" in upper_name or "MAGISKTOP" in upper_name or (path / "collectors").exists() and (path / "discovery").exists():
            return ProjectType.SCIENTIFIC, ProjectRole.SCIENTIFIC_DATA_PLANE
        elif "COMMAND-CENTER" in upper_name or "SALAMANDER" in upper_name:
            return ProjectType.CONTROL_PLANE, ProjectRole.ORCHESTRATION_OBSERVABILITY
        elif "TELEMETRY" in upper_name or "WEATHER" in upper_name:
            return ProjectType.TELEMETRY, ProjectRole.ENVIRONMENTAL_COLLECTION
        elif "ARCHIVE" in upper_name or "XENOBIOLOGICAL" in upper_name:
            return ProjectType.RESEARCH_ARCHIVE, ProjectRole.BIOLOGICAL_ARCHIVE
        elif "SONIC-FORGE" in upper_name or (path / "frontend").exists() and (path / "storage").exists():
            return ProjectType.APPLICATION, ProjectRole.EXPERIMENTAL_SYSTEM
        return ProjectType.APPLICATION, ProjectRole.GENERAL_PROJECT

    def _detect_capabilities(self, p: Path, p_type: ProjectType, tech: TechnologyStack) -> ProjectCapabilities:
        caps = ProjectCapabilities()
        if p_type == ProjectType.SCIENTIFIC or (p / "collectors").exists():
            caps.can_collect = True
            caps.can_process = True
            caps.can_discover = True
            caps.can_export = True
        elif p_type == ProjectType.CONTROL_PLANE:
            caps.can_serve_api = True
            caps.can_serve_ui = True
        elif (p / "frontend").exists() or (p / "ui").exists():
            caps.can_serve_ui = True
            caps.can_serve_api = (p / "api").exists()
        return caps

    def _detect_interfaces(self, p: Path, tech: TechnologyStack) -> ProjectInterfaces:
        interfaces = ProjectInterfaces()
        if (p / "api").exists():
            interfaces.api_endpoints = ["/api/health", "/api/status"]
        if (p / "frontend").exists():
            interfaces.web_ui_url = "http://localhost:5173"
        return interfaces

    def _detect_integration(self, p: Path, p_type: ProjectType) -> ProjectIntegration:
        integration = ProjectIntegration()
        if p_type == ProjectType.SCIENTIFIC:
            integration.adapter_type = "scientific_core"
            integration.data_source_paths = ["data/raw", "data/processed", "data/exports", "data/quarantine"]
            integration.log_paths = ["logs"]
            integration.schema_paths = ["schemas"]
        else:
            integration.adapter_type = "generic_project"
        return integration

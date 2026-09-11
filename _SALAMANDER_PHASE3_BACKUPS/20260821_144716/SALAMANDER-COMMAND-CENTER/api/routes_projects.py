"""Project registry endpoints for Salamander Command Center."""

from typing import List
from fastapi import APIRouter, HTTPException
from core.models import ProjectRecord
from registry.store import project_registry

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get("", response_model=List[ProjectRecord])
def list_projects():
    """List all discovered projects in the ecosystem registry."""
    return project_registry.get_all()


@router.get("/summary")
def get_projects_summary():
    """Get high-level summary count of projects by classification."""
    return project_registry.summary()


@router.post("/refresh", response_model=List[ProjectRecord])
def refresh_projects():
    """Trigger a fresh read-only scan of the projects ecosystem."""
    return project_registry.refresh()


@router.get("/{name}", response_model=ProjectRecord)
def get_project_by_name(name: str):
    """Retrieve detailed project record by name."""
    record = project_registry.get_by_name(name)
    if not record:
        raise HTTPException(status_code=404, detail=f"Project '{name}' not found in registry.")
    return record

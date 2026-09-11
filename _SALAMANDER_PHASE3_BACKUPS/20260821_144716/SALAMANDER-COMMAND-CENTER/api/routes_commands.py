"""Commands execution endpoints for Salamander Command Center."""

from typing import List
from fastapi import APIRouter, HTTPException, Query
from commands.allowlist import AllowlistedCommand
from commands.dispatcher import (
    CommandExecutionRequest,
    CommandExecutionResponse,
    command_dispatcher,
)
from core.exceptions import UnauthorizedCommandError

router = APIRouter(prefix="/api/commands", tags=["Commands"])


@router.get("/allowlist", response_model=List[AllowlistedCommand])
def get_command_allowlist():
    """Retrieve list of all authorized read-only commands."""
    return command_dispatcher.get_allowlist()


@router.get("/history", response_model=List[dict])
def get_command_history(limit: int = Query(50, ge=1, le=200)):
    """Retrieve historical command execution logs."""
    return command_dispatcher.get_history(limit=limit)


@router.post("/run", response_model=CommandExecutionResponse)
def execute_command(req: CommandExecutionRequest):
    """Safely execute an authorized command from the allowlist."""
    try:
        return command_dispatcher.execute(req)
    except UnauthorizedCommandError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

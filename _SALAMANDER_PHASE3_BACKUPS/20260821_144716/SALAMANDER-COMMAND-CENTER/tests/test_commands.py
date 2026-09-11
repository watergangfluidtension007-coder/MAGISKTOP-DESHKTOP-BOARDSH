"""Tests for allowlisted command dispatcher and execution safety."""

import pytest
from commands.dispatcher import CommandDispatcher, CommandExecutionRequest
from core.exceptions import UnauthorizedCommandError


def test_command_dispatcher_allowlist():
    dispatcher = CommandDispatcher()
    allowlist = dispatcher.get_allowlist()
    ids = [cmd.command_id for cmd in allowlist]
    
    assert "system.health" in ids
    assert "project.health" in ids
    assert "collector.status" in ids
    assert "pipeline.status" in ids
    assert "discovery.status" in ids
    assert "docker.status" in ids
    assert "diagnostics.run" in ids


def test_command_execution_system_health():
    dispatcher = CommandDispatcher()
    res = dispatcher.execute(CommandExecutionRequest(command="system.health"))
    
    assert res.status == "success"
    assert "cpu_percent" in res.result


def test_command_execution_diagnostics_run():
    dispatcher = CommandDispatcher()
    res = dispatcher.execute(CommandExecutionRequest(command="diagnostics.run"))
    
    assert res.status == "success"
    assert "diagnostics_status" in res.result


def test_command_dispatcher_blocks_unauthorized():
    dispatcher = CommandDispatcher()
    
    # Arbitrary / shell command injection attempts
    dangerous_commands = [
        "rm -rf /",
        "powershell Get-Process",
        "cmd.exe /c dir",
        "system.reboot",
        "execute.custom",
        "cat /etc/passwd",
    ]
    
    for cmd in dangerous_commands:
        with pytest.raises(UnauthorizedCommandError):
            dispatcher.execute(CommandExecutionRequest(command=cmd))

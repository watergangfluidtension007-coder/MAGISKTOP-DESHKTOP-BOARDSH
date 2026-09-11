"""Custom exceptions for Salamander Command Center."""

class CommandCenterError(Exception):
    """Base exception for Salamander Command Center."""
    pass

class ProjectNotFoundError(CommandCenterError):
    """Raised when a requested project is not in the registry."""
    pass

class AdapterError(CommandCenterError):
    """Raised when an adapter fails or encounters an invalid state."""
    pass

class UnauthorizedCommandError(CommandCenterError):
    """Raised when an un-allowlisted or unauthorized command is attempted."""
    pass

class RegistryScanError(CommandCenterError):
    """Raised when the registry scanner encounters an unrecoverable error."""
    pass

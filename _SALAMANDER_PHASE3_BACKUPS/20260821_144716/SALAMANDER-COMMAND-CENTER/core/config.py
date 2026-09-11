"""Core configuration for Salamander Command Center."""

from pathlib import Path
from pydantic import BaseModel, Field
import os


class Settings(BaseModel):
    """Command Center runtime settings."""
    app_name: str = "Salamander Command Center"
    app_version: str = "0.1.0-alpha"
    environment: str = "development"
    debug: bool = False
    
    # Base paths
    base_dir: Path = Field(default_factory=lambda: Path(os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))))
    projects_root: Path = Field(default_factory=lambda: Path(r"C:\Users\KALIC\projects"))
    scientific_core_path: Path = Field(default_factory=lambda: Path(r"C:\Users\KALIC\projects\MAGISKTOP-SCIENTIFIC-CORE"))
    home_dir: Path = Field(default_factory=lambda: Path(r"C:\Users\KALIC"))
    
    # Server settings
    host: str = "127.0.0.1"
    port: int = 8765
    
    # Storage and logs
    data_dir: Path = Field(default_factory=lambda: Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))))
    events_log_file: Path = Field(default_factory=lambda: Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "events", "events.jsonl"))))
    audit_log_file: Path = Field(default_factory=lambda: Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "audit", "audit.jsonl"))))
    
    # Security boundaries (Forbidden path substrings & patterns)
    forbidden_directories: list[str] = [
        ".ssh",
        ".aws",
        ".azure",
        ".gemini",
        ".docker",
        "AppData",
        "Secrets",
    ]
    
    forbidden_file_patterns: list[str] = [
        "*.pem",
        "*.key",
        "*.pfx",
        "id_rsa*",
        "id_ed25519*",
        "credentials",
        ".env",
        ".env.local",
        ".env.production",
        "secrets.json",
        "secrets.yaml",
        "token.json",
    ]


settings = Settings()

"""Runner script for Salamander Command Center FastAPI Server."""

import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import uvicorn
from core.config import settings

def main():
    print(f"==================================================")
    print(f" SALAMANDER COMMAND CENTER // MASTER CONTROL PLANE")
    print(f"==================================================")
    print(f" Environment: {settings.environment}")
    print(f" Host:        http://{settings.host}:{settings.port}")
    print(f" UI Console:  http://{settings.host}:{settings.port}/ui/index.html")
    print(f" API Docs:    http://{settings.host}:{settings.port}/docs")
    print(f" Mode:        READ-ONLY CONTROL PLANE (Phase 1)")
    print(f"==================================================")
    
    uvicorn.run(
        "api.server:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )

if __name__ == "__main__":
    main()

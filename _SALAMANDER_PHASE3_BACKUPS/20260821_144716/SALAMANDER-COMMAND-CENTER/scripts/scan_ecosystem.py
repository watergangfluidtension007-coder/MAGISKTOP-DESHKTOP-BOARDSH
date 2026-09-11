"""Standalone ecosystem scanner script for Salamander Command Center."""

import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from registry.store import project_registry

def main():
    print("Scanning ecosystem under projects root...")
    projects = project_registry.refresh()
    print(f"\nDiscovered {len(projects)} projects:\n")
    for p in projects:
        print(f"[*] {p.name}")
        print(f"    Type:       {p.project_type.value}")
        print(f"    Role:       {p.role.value}")
        print(f"    Language:   {p.technology.language}")
        print(f"    Framework:  {p.technology.framework}")
        print(f"    Location:   {p.path}")
        print(f"    Git Repo:   {p.git.is_repo} (Branch: {p.git.branch})")
        print(f"    Capabilities: collect={p.capabilities.can_collect}, process={p.capabilities.can_process}, discover={p.capabilities.can_discover}")
        print()

if __name__ == "__main__":
    main()

"""FastAPI Application Server for Salamander Command Center."""

from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from api.routes_adapters import router as adapters_router
from api.routes_commands import router as commands_router
from api.routes_correlation import router as correlation_router
from api.routes_events import router as events_router
from api.routes_health import router as health_router
from api.routes_jobs import router as jobs_router
from api.routes_nodes import router as nodes_router
from api.routes_overview import router as overview_router
from api.routes_projects import router as projects_router
from api.routes_science import router as science_router
from api.routes_systems import router as systems_router
from core.config import settings

app = FastAPI(
    title="Salamander Command Center",
    description="Operational nervous system and persistent control plane for local computing, scientific, and telemetry ecosystems.",
    version="0.2.0-phase2",
)

# Enable CORS for local console interfaces
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(health_router)
app.include_router(projects_router)
app.include_router(events_router)
app.include_router(jobs_router)
app.include_router(adapters_router)
app.include_router(nodes_router)
app.include_router(correlation_router)
app.include_router(systems_router)
app.include_router(science_router)
app.include_router(commands_router)
app.include_router(overview_router)

# Mount Static UI
ui_dir = Path(__file__).resolve().parent.parent / "ui"
if ui_dir.exists():
    app.mount("/ui", StaticFiles(directory=str(ui_dir), html=True), name="ui")


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root to UI."""
    return RedirectResponse(url="/ui/index.html")

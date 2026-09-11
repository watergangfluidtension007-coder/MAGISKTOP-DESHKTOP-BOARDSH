-- Salamander Command Center Operational Database Schema
-- Local SQLite operational state store (Operational metadata only)

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    path TEXT NOT NULL,
    project_type TEXT NOT NULL,
    role TEXT NOT NULL,
    description TEXT,
    technology_json TEXT,
    git_json TEXT,
    health TEXT NOT NULL,
    capabilities_json TEXT,
    interfaces_json TEXT,
    integration_json TEXT,
    readme_excerpt TEXT,
    discovered_at TEXT NOT NULL,
    last_checked_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS adapters (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    adapter_type TEXT NOT NULL,
    target_path TEXT,
    status TEXT NOT NULL,
    capabilities_json TEXT,
    metadata_json TEXT,
    last_health_check TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS systems (
    id TEXT PRIMARY KEY,
    hostname TEXT NOT NULL UNIQUE,
    platform TEXT NOT NULL,
    architecture TEXT NOT NULL,
    cpu_count_logical INTEGER,
    cpu_count_physical INTEGER,
    last_seen TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    event_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    source TEXT NOT NULL,
    project TEXT NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    payload_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp);
CREATE INDEX IF NOT EXISTS idx_events_correlation ON events(correlation_id);
CREATE INDEX IF NOT EXISTS idx_events_project ON events(project);
CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);

CREATE TABLE IF NOT EXISTS audit_events (
    audit_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    operator TEXT NOT NULL,
    action TEXT NOT NULL,
    target TEXT NOT NULL,
    result TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    details_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_audit_correlation ON audit_events(correlation_id);

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL,
    source TEXT NOT NULL,
    schedule TEXT,
    enabled INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS job_runs (
    run_id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL,
    duration REAL,
    records_processed INTEGER DEFAULT 0,
    error TEXT,
    correlation_id TEXT NOT NULL,
    FOREIGN KEY(job_id) REFERENCES jobs(job_id)
);
CREATE INDEX IF NOT EXISTS idx_job_runs_job ON job_runs(job_id);
CREATE INDEX IF NOT EXISTS idx_job_runs_correlation ON job_runs(correlation_id);

CREATE TABLE IF NOT EXISTS health_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    system TEXT NOT NULL,
    component TEXT NOT NULL,
    status TEXT NOT NULL,
    metrics_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_health_timestamp ON health_snapshots(timestamp);
CREATE INDEX IF NOT EXISTS idx_health_system ON health_snapshots(system);

CREATE TABLE IF NOT EXISTS commands (
    command_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    operator TEXT NOT NULL,
    command TEXT NOT NULL,
    target TEXT,
    arguments_json TEXT,
    result_json TEXT,
    duration REAL,
    status TEXT NOT NULL,
    correlation_id TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_commands_correlation ON commands(correlation_id);

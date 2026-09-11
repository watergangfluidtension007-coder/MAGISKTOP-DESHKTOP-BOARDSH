// Salamander Command Center UI Engine - Phase 2 Operational Integration

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  loadOperationalOverview();
  setInterval(loadOperationalOverview, 5000); // 5s telemetry pulse
});

function initTabs() {
  const tabs = document.querySelectorAll(".nav-tab");
  tabs.forEach(tab => {
    tab.addEventListener("click", () => {
      tabs.forEach(t => t.classList.remove("active"));
      tab.classList.add("active");

      const targetId = tab.getAttribute("data-tab");
      document.querySelectorAll(".tab-pane").forEach(pane => pane.classList.remove("active"));
      const targetPane = document.getElementById(targetId);
      if (targetPane) {
        targetPane.classList.add("active");
        onTabActivated(targetId);
      }
    });
  });
}

function onTabActivated(tabId) {
  if (tabId === "tab-jobs") loadJobsView();
  if (tabId === "tab-nodes") loadNodesView();
  if (tabId === "tab-projects") loadProjectsTable();
  if (tabId === "tab-systems") loadSystemsView();
  if (tabId === "tab-science") loadScienceView();
  if (tabId === "tab-discovery") loadDiscoveryView();
  if (tabId === "tab-pipelines") loadPipelinesView();
  if (tabId === "tab-events") loadFullEventsView();
  if (tabId === "tab-history") loadHistoryView();
}

async function loadOperationalOverview() {
  try {
    const res = await fetch("/api/overview");
    if (!res.ok) return;
    const data = await res.json();

    // System
    document.getElementById("ov-sys-status").innerText = capitalize(data.system.status);
    document.getElementById("ov-cpu-val").innerText = `${data.system.cpu_percent}%`;
    document.getElementById("ov-cpu-bar").style.width = `${Math.min(data.system.cpu_percent, 100)}%`;
    document.getElementById("ov-mem-val").innerText = `${data.system.memory_percent}%`;
    document.getElementById("ov-mem-bar").style.width = `${Math.min(data.system.memory_percent, 100)}%`;
    document.getElementById("host-name-badge").innerText = data.system.hostname;

    // Scientific Core
    document.getElementById("ov-sci-status").innerText = capitalize(data.scientific_core.status);
    document.getElementById("ov-sci-raw").innerText = data.scientific_core.raw_count;
    document.getElementById("ov-sci-proc").innerText = data.scientific_core.processed_count;
    document.getElementById("ov-sci-quar").innerText = data.scientific_core.quarantine_count;

    // Projects
    document.getElementById("ov-proj-count").innerText = data.projects.discovered_total;
    
    // Header Indicators
    updateDot("hdr-system-dot", data.system.status);
    updateDot("hdr-sci-dot", data.scientific_core.status);
    updateDot("hdr-docker-dot", data.docker.status);
    document.getElementById("hdr-docker-label").innerText = `DOCKER: ${data.docker.status.toUpperCase()}`;

    // Collectors & Pipelines
    document.getElementById("ov-coll-healthy").innerText = data.collectors.healthy;
    document.getElementById("ov-coll-degraded").innerText = data.collectors.degraded;
    document.getElementById("ov-pipe-running").innerText = data.pipelines.running;
    document.getElementById("ov-pipe-failed").innerText = data.pipelines.failed;

    // Events feed
    renderEvents(document.getElementById("ov-events-feed"), data.events);

    // Discoveries highlight
    renderDiscoveries(document.getElementById("ov-discoveries-list"), data.discoveries.items);

  } catch (err) {
    console.error("Overview refresh error:", err);
  }
}

function updateDot(elementId, status) {
  const dot = document.getElementById(elementId);
  if (!dot) return;
  dot.className = "status-dot";
  if (status === "online" || status === "healthy" || status === "completed") {
    // default green
  } else if (status === "degraded" || status === "warning" || status === "running") {
    dot.classList.add("warning");
  } else {
    dot.classList.add("error");
  }
}

function renderEvents(container, events) {
  if (!container || !events) return;
  if (events.length === 0) {
    container.innerHTML = `<div style="color: var(--text-subtle); padding: 10px;">No operational events recorded yet.</div>`;
    return;
  }

  container.innerHTML = events.map(evt => `
    <div class="event-card">
      <div>
        <span class="badge badge-${evt.severity}">${evt.severity}</span>
        <span class="event-type" style="margin-left: 8px;">${escapeHtml(evt.event_type)}</span>
        <span style="color: var(--text-muted); margin-left: 6px;">[${escapeHtml(evt.project)}]</span>
        ${evt.correlation_id ? `<span style="color: var(--color-cyan); font-size: 0.65rem; margin-left: 8px;">(${escapeHtml(evt.correlation_id)})</span>` : ""}
      </div>
      <div class="event-meta">
        ${new Date(evt.timestamp).toLocaleTimeString()}
      </div>
    </div>
  `).join("");
}

function renderDiscoveries(container, items) {
  if (!container || !items) return;
  if (items.length === 0) {
    container.innerHTML = `<div style="color: var(--text-subtle); font-size: 0.8rem;">No recent discoveries recorded.</div>`;
    return;
  }

  container.innerHTML = items.map(d => `
    <div style="background: var(--bg-secondary); border: 1px solid var(--border-color); border-radius: 6px; padding: 12px; margin-bottom: 8px;">
      <div style="font-size: 0.8rem; font-weight: bold; color: var(--color-salamander); margin-bottom: 4px;">${escapeHtml(d.discovery_id)}</div>
      <div style="font-size: 0.8rem; color: var(--text-main); font-weight: 600;">${escapeHtml(d.discovery_title)}</div>
      <div style="font-size: 0.7rem; color: var(--text-subtle); margin-top: 6px; font-family: var(--font-mono);">
        Source: ${escapeHtml(d.source)}
      </div>
    </div>
  `).join("");
}

async function runCommand(commandName) {
  const terminal = document.getElementById("command-terminal");
  terminal.innerText = `> Dispatching allowlisted command: ${commandName}...\n`;

  try {
    const res = await fetch("/api/commands/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        command: commandName,
        operator: "console_operator",
        parameters: {}
      })
    });

    const data = await res.json();
    if (!res.ok) {
      terminal.innerText += `\n[ERROR ${res.status}] ${data.detail || "Command execution rejected."}\n`;
      return;
    }

    terminal.innerText += `\n[SUCCESS] Execution ID: ${data.execution_id} // Correlation: ${data.correlation_id}\n`;
    terminal.innerText += JSON.stringify(data.result, null, 2);
    
    // Refresh overview after command
    loadOperationalOverview();
  } catch (err) {
    terminal.innerText += `\n[NETWORK ERROR] Failed to communicate with command bus: ${err.message}`;
  }
}

// ==================== JOBS VIEW ====================
async function loadJobsView() {
  try {
    const res = await fetch("/api/jobs");
    const jobs = await res.json();
    const catalog = document.getElementById("jobs-catalog-container");
    if (catalog) {
      catalog.innerHTML = `
        <div class="dashboard-grid">
          ${jobs.map(j => `
            <div class="card col-4">
              <div class="card-title">
                <span>${escapeHtml(j.name)}</span>
                <span class="badge badge-info">${escapeHtml(j.type)}</span>
              </div>
              <div class="status-row"><span>Job ID</span><code style="color: var(--color-cyan);">${escapeHtml(j.job_id)}</code></div>
              <div class="status-row"><span>Source</span><span>${escapeHtml(j.source)}</span></div>
              <div class="status-row"><span>Schedule</span><span>${escapeHtml(j.schedule || "manual")}</span></div>
              <div class="status-row"><span>Status</span><strong>${escapeHtml(j.status)}</strong></div>
              <button class="btn-command" style="width: 100%; margin-top: 12px;" onclick="triggerJobRun('${j.job_id}')">Execute Job</button>
            </div>
          `).join("")}
        </div>
      `;
    }

    const runsRes = await fetch("/api/jobs/job_collector_sync/runs?limit=20");
    const runs = await runsRes.json();
    const tbody = document.getElementById("job-runs-tbody");
    if (tbody) {
      tbody.innerHTML = runs.map(r => `
        <tr>
          <td><code style="color: var(--color-salamander);">${escapeHtml(r.run_id)}</code></td>
          <td><strong>${escapeHtml(r.job_id)}</strong></td>
          <td>${new Date(r.started_at).toLocaleTimeString()}</td>
          <td><span class="badge badge-${r.status === 'completed' ? 'info' : 'error'}">${escapeHtml(r.status)}</span></td>
          <td>${r.duration}s</td>
          <td>${r.records_processed}</td>
          <td><span style="color: var(--color-cyan); font-size: 0.75rem;">${escapeHtml(r.correlation_id)}</span></td>
        </tr>
      `).join("");
    }
  } catch (err) {
    console.error("Jobs load error:", err);
  }
}

async function triggerJobRun(jobId) {
  try {
    const res = await fetch(`/api/jobs/${jobId}/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({})
    });
    const data = await res.json();
    alert(`Job ${jobId} executed!\nRun ID: ${data.run_id}\nStatus: ${data.status}\nDuration: ${data.duration}s\nRecords: ${data.records_processed}`);
    loadJobsView();
  } catch (err) {
    alert(`Job trigger failed: ${err.message}`);
  }
}

// ==================== NODES VIEW ====================
async function loadNodesView() {
  try {
    const res = await fetch("/api/nodes/misanthrope");
    const data = await res.json();
    const container = document.getElementById("nodes-detailed-view");
    if (!container) return;

    const m = data.metrics;
    container.innerHTML = `
      <div class="dashboard-grid">
        <div class="card col-4">
          <div class="card-title">NODE IDENTITY & PLATFORM</div>
          <div class="status-row"><span>Node ID</span><strong>${escapeHtml(data.node_id)}</strong></div>
          <div class="status-row"><span>Hostname</span><strong>${escapeHtml(m.hostname)}</strong></div>
          <div class="status-row"><span>Status</span><span class="badge badge-info">${escapeHtml(m.status)}</span></div>
          <div class="status-row"><span>Uptime</span><strong>${m.uptime_seconds}s</strong></div>
        </div>
        <div class="card col-4">
          <div class="card-title">COMPUTE RESOURCES</div>
          <div class="status-row"><span>CPU Usage</span><strong>${m.cpu.usage_percent}% (${m.cpu.cores} Cores)</strong></div>
          <div class="gauge-bar-container"><div class="gauge-bar" style="width: ${m.cpu.usage_percent}%;"></div></div>
          <div class="status-row" style="margin-top: 8px;"><span>RAM Usage</span><strong>${m.memory.used_gb} / ${m.memory.total_gb} GB (${m.memory.percent}%)</strong></div>
          <div class="gauge-bar-container"><div class="gauge-bar" style="width: ${m.memory.percent}%; background: var(--color-purple);"></div></div>
          <div class="status-row" style="margin-top: 8px;"><span>Storage</span><strong>${m.disk.used_gb} / ${m.disk.total_gb} GB (${m.disk.percent}%)</strong></div>
        </div>
        <div class="card col-4">
          <div class="card-title">TELEMETRY & SERVICES</div>
          <div class="status-row"><span>Weather Feed</span><span class="badge badge-info">${m.scientific_telemetry.weather_feed}</span></div>
          <div class="status-row"><span>Ocean Feed</span><span class="badge badge-info">${m.scientific_telemetry.ocean_feed}</span></div>
          <div class="status-row"><span>Space Weather</span><span class="badge badge-info">${m.scientific_telemetry.space_weather_feed}</span></div>
          <div class="status-row"><span>Microclimate</span><span class="badge badge-info">${m.scientific_telemetry.microclimate_feed}</span></div>
        </div>
      </div>
    `;
  } catch (err) {
    console.error("Nodes view error:", err);
  }
}

// ==================== CORRELATION TRACE ====================
async function inspectCorrelation() {
  const input = document.getElementById("corr-input");
  const corrId = input.value.trim();
  const box = document.getElementById("correlation-results-box");
  if (!corrId) {
    box.innerHTML = `<div style="color: var(--color-warning);">Please enter a correlation ID.</div>`;
    return;
  }

  box.innerHTML = `Loading correlation trace for <code>${escapeHtml(corrId)}</code>...`;
  try {
    const res = await fetch(`/api/correlation/${encodeURIComponent(corrId)}`);
    const trace = await res.json();

    box.innerHTML = `
      <div style="margin-bottom: 12px; font-family: var(--font-mono); font-size: 0.85rem;">
        <strong>Trace:</strong> <code style="color: var(--color-cyan);">${escapeHtml(trace.correlation_id)}</code> // 
        Events: <strong>${trace.events_count}</strong> | Job Runs: <strong>${trace.job_runs_count}</strong> | Commands: <strong>${trace.commands_count}</strong>
      </div>
      <div class="dashboard-grid">
        <div class="card col-6">
          <div class="card-title">LINKED EVENTS (${trace.events.length})</div>
          <div class="event-feed">
            ${trace.events.map(e => `
              <div class="event-card">
                <div><span class="badge badge-${e.severity}">${e.severity}</span> <strong>${escapeHtml(e.event_type)}</strong></div>
                <div class="event-meta">${new Date(e.timestamp).toLocaleTimeString()}</div>
              </div>
            `).join("") || "<div style='color: var(--text-subtle);'>None</div>"}
          </div>
        </div>
        <div class="card col-6">
          <div class="card-title">LINKED JOB RUNS & COMMANDS</div>
          <div style="font-family: var(--font-mono); font-size: 0.8rem;">
            ${trace.job_runs.map(r => `
              <div class="status-row"><span>Job Run: <strong>${escapeHtml(r.job_id)}</strong></span><span class="badge badge-info">${escapeHtml(r.status)} (${r.duration}s)</span></div>
            `).join("")}
            ${trace.commands.map(c => `
              <div class="status-row"><span>Command: <strong>${escapeHtml(c.command)}</strong></span><span class="badge badge-info">${escapeHtml(c.status)}</span></div>
            `).join("")}
            ${trace.job_runs.length === 0 && trace.commands.length === 0 ? "<div style='color: var(--text-subtle);'>None</div>" : ""}
          </div>
        </div>
      </div>
    `;
  } catch (err) {
    box.innerHTML = `<div style="color: var(--color-error);">Failed to load correlation trace: ${err.message}</div>`;
  }
}

// ==================== HISTORY VIEW ====================
async function loadHistoryView() {
  try {
    const cmdRes = await fetch("/api/commands/history?limit=25");
    const cmds = await cmdRes.json();
    const cmdList = document.getElementById("commands-history-list");
    if (cmdList) {
      cmdList.innerHTML = cmds.map(c => `
        <div class="status-row">
          <div>
            <strong>${escapeHtml(c.command)}</strong>
            <span style="color: var(--text-subtle); font-size: 0.7rem; display: block;">by ${escapeHtml(c.operator)} (${escapeHtml(c.correlation_id)})</span>
          </div>
          <div>
            <span class="badge badge-${c.status === 'success' ? 'info' : 'error'}">${escapeHtml(c.status)}</span>
            <span style="color: var(--text-subtle); font-size: 0.75rem; margin-left: 6px;">${c.duration}s</span>
          </div>
        </div>
      `).join("") || "<div style='color: var(--text-subtle);'>No command history recorded.</div>";
    }

    const hlthRes = await fetch("/api/health/history?limit=25");
    const hlths = await hlthRes.json();
    const hlthList = document.getElementById("health-history-list");
    if (hlthList) {
      hlthList.innerHTML = hlths.map(h => `
        <div class="status-row">
          <div>
            <strong>${escapeHtml(h.system)} // ${escapeHtml(h.component)}</strong>
            <span style="color: var(--text-subtle); font-size: 0.7rem; display: block;">${new Date(h.timestamp).toLocaleTimeString()}</span>
          </div>
          <span class="badge badge-${h.status === 'online' ? 'info' : 'warning'}">${escapeHtml(h.status)}</span>
        </div>
      `).join("") || "<div style='color: var(--text-subtle);'>No health snapshots recorded.</div>";
    }
  } catch (err) {
    console.error("History load error:", err);
  }
}

async function loadProjectsTable() {
  try {
    const res = await fetch("/api/projects");
    const projects = await res.json();
    const tbody = document.getElementById("projects-tbody");
    if (!tbody) return;

    tbody.innerHTML = projects.map(p => `
      <tr>
        <td><strong>${escapeHtml(p.name)}</strong></td>
        <td><span class="badge badge-info">${escapeHtml(p.project_type)}</span></td>
        <td style="color: var(--text-muted);">${escapeHtml(p.role)}</td>
        <td>${escapeHtml(p.technology.language || "Unknown")} ${p.technology.framework ? `(${escapeHtml(p.technology.framework)})` : ""}</td>
        <td>${p.git.is_repo ? `<span style="color: var(--color-online);">git (${escapeHtml(p.git.branch || "main")})</span>` : "<span style='color: var(--text-subtle);'>none</span>"}</td>
        <td><span class="status-dot"></span> ${escapeHtml(p.health)}</td>
        <td style="color: var(--text-subtle); font-size: 0.75rem;">${escapeHtml(p.path)}</td>
      </tr>
    `).join("");
  } catch (err) {
    console.error("Failed to load projects:", err);
  }
}

async function refreshProjects() {
  await runCommand("ecosystem.scan");
  loadProjectsTable();
}

async function loadSystemsView() {
  try {
    const res = await fetch("/api/systems");
    const data = await res.json();
    
    const sysBox = document.getElementById("sys-details-box");
    if (sysBox) {
      sysBox.innerHTML = `
        <div class="status-row"><span>Hostname</span><strong>${escapeHtml(data.local_host.hostname)}</strong></div>
        <div class="status-row"><span>OS Platform</span><strong>${escapeHtml(data.local_host.os)} ${escapeHtml(data.local_host.os_release)}</strong></div>
        <div class="status-row"><span>Architecture</span><strong>${escapeHtml(data.local_host.architecture)}</strong></div>
        <div class="status-row"><span>Logical CPUs</span><strong>${data.local_host.cpu_count_logical}</strong></div>
        <div class="status-row"><span>Physical CPUs</span><strong>${data.local_host.cpu_count_physical}</strong></div>
      `;
    }

    const dockerBox = document.getElementById("docker-details-box");
    if (dockerBox) {
      dockerBox.innerHTML = `
        <div class="status-row"><span>CLI Available</span><strong>${data.docker_engine.cli_installed ? "Yes" : "No"}</strong></div>
        <div class="status-row"><span>Binary Path</span><strong>${escapeHtml(data.docker_engine.cli_path || "Not Found")}</strong></div>
        <div class="status-row"><span>Status</span><span class="badge badge-warning">ISOLATED / SAFE</span></div>
      `;
    }
  } catch (err) {
    console.error("Systems load error:", err);
  }
}

async function loadScienceView() {
  try {
    const res = await fetch("/api/science/summary");
    const sci = await res.json();

    const partBox = document.getElementById("science-partitions-box");
    if (partBox) {
      partBox.innerHTML = `
        <div class="dashboard-grid">
          <div class="card col-3"><div class="metric-label">RAW OBSERVATIONS</div><div class="metric-big">${sci.raw_observations_count}</div></div>
          <div class="card col-3"><div class="metric-label">PROCESSED PARQUET</div><div class="metric-big">${sci.processed_records_count}</div></div>
          <div class="card col-3"><div class="metric-label">QUARANTINE ISOLATION</div><div class="metric-big">${sci.quarantine_count}</div></div>
          <div class="card col-3"><div class="metric-label">CURATED EXPORTS</div><div class="metric-big">${sci.exports_count}</div></div>
        </div>
      `;
    }

    const collRes = await fetch("/api/science/collectors");
    const collectors = await collRes.json();
    const collList = document.getElementById("science-collectors-list");
    if (collList) {
      collList.innerHTML = collectors.map(c => `
        <div class="status-row">
          <span><span class="status-dot"></span> <strong>${escapeHtml(c.name)}</strong></span>
          <span class="badge badge-info">${escapeHtml(c.source)}</span>
        </div>
      `).join("");
    }

    const pipeRes = await fetch("/api/science/pipelines");
    const pipelines = await pipeRes.json();
    const pipeList = document.getElementById("science-pipelines-list");
    if (pipeList) {
      pipeList.innerHTML = pipelines.map(p => `
        <div class="status-row">
          <span><span class="status-dot"></span> <strong>${escapeHtml(p.name)}</strong></span>
          <span style="color: var(--text-muted); font-size: 0.75rem;">Stage: ${escapeHtml(p.stage)}</span>
        </div>
      `).join("");
    }

  } catch (err) {
    console.error("Science view error:", err);
  }
}

async function loadDiscoveryView() {
  try {
    const res = await fetch("/api/science/provenance");
    const items = await res.json();
    const list = document.getElementById("discovery-provenance-list");
    if (!list) return;

    list.innerHTML = items.map(d => `
      <div class="provenance-chain">
        <div style="font-size: 0.95rem; font-weight: bold; color: var(--color-salamander); margin-bottom: 8px;">
          ${escapeHtml(d.discovery_id)} // ${escapeHtml(d.discovery_title)}
        </div>
        
        <div class="provenance-node">
          <div class="node-icon">01</div>
          <div class="node-content">
            <div class="node-label">Discovery Entity</div>
            <div class="node-value">${escapeHtml(d.discovery_title)}</div>
          </div>
        </div>
        <div class="node-connector"></div>

        <div class="provenance-node">
          <div class="node-icon">02</div>
          <div class="node-content">
            <div class="node-label">Detection Algorithm & Model</div>
            <div class="node-value">${escapeHtml(d.algorithm)}</div>
          </div>
        </div>
        <div class="node-connector"></div>

        <div class="provenance-node">
          <div class="node-icon">03</div>
          <div class="node-content">
            <div class="node-label">Validated & Processed Observations</div>
            <div class="node-value" style="color: var(--color-cyan);">${escapeHtml(d.processed_observation_ref)}</div>
          </div>
        </div>
        <div class="node-connector"></div>

        <div class="provenance-node">
          <div class="node-icon">04</div>
          <div class="node-content">
            <div class="node-label">Immutable Raw Ingestion</div>
            <div class="node-value" style="color: var(--color-warning);">${escapeHtml(d.raw_observation_ref)}</div>
          </div>
        </div>
        <div class="node-connector"></div>

        <div class="provenance-node">
          <div class="node-icon">05</div>
          <div class="node-content">
            <div class="node-label">Telemetry Source / Station</div>
            <div class="node-value">${escapeHtml(d.source)}</div>
          </div>
        </div>

      </div>
    `).join("");

  } catch (err) {
    console.error("Discovery load error:", err);
  }
}

async function loadPipelinesView() {
  try {
    const res = await fetch("/api/science/pipelines");
    const pipelines = await res.json();
    const container = document.getElementById("full-pipelines-container");
    if (!container) return;

    container.innerHTML = `
      <table class="console-table">
        <thead>
          <tr>
            <th>Pipeline Identifier</th>
            <th>Operational Stage</th>
            <th>Health Status</th>
            <th>Items Processed</th>
          </tr>
        </thead>
        <tbody>
          ${pipelines.map(p => `
            <tr>
              <td><strong>${escapeHtml(p.name)}</strong></td>
              <td><span class="badge badge-info">${escapeHtml(p.stage)}</span></td>
              <td><span class="status-dot"></span> ${escapeHtml(p.status)}</td>
              <td>${p.items_processed}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (err) {
    console.error("Pipelines load error:", err);
  }
}

async function loadFullEventsView() {
  try {
    const res = await fetch("/api/events?limit=100");
    const events = await res.json();
    renderEvents(document.getElementById("full-events-feed"), events);
  } catch (err) {
    console.error("Events full load error:", err);
  }
}

function capitalize(str) {
  if (!str) return "";
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function escapeHtml(unsafe) {
  if (unsafe == null) return "";
  return String(unsafe)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

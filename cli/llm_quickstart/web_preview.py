"""
Web preview server — embedded admin dashboard and JSON API.

Provides a lightweight HTTP server (using only the Python standard library)
that serves a dark-themed management UI alongside JSON endpoints for
project status and system information.
"""

import json
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from llm_quickstart.detector import detect_all, SystemInfo
from llm_quickstart.projects import LLM_PROJECTS
from llm_quickstart.runner import ProjectRunner


# ---------------------------------------------------------------------------
# Embedded HTML page (dark theme)
# ---------------------------------------------------------------------------

ADMIN_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LLM Quickstart Dashboard</title>
<style>
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --border: #30363d;
    --text: #e6edf3;
    --muted: #8b949e;
    --green: #3fb950;
    --red: #f85149;
    --yellow: #d29922;
    --cyan: #58a6ff;
    --accent: #2f81f7;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 24px;
    min-height: 100vh;
  }
  h1 {
    font-size: 1.6rem;
    margin-bottom: 4px;
  }
  .subtitle { color: var(--muted); margin-bottom: 24px; }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    transition: border-color .15s;
  }
  .card:hover { border-color: var(--accent); }
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  .card-title { font-weight: 600; font-size: 1.05rem; }
  .status-badge {
    font-size: .75rem;
    padding: 2px 8px;
    border-radius: 12px;
    font-weight: 500;
  }
  .status-running { background: #1b3a24; color: var(--green); }
  .status-stopped { background: #2d1b1a; color: var(--red); }
  .card-desc { font-size: .85rem; color: var(--muted); margin-bottom: 8px; line-height: 1.4; }
  .card-meta { font-size: .8rem; color: var(--muted); }
  .card-meta span { margin-right: 16px; }
  .stats {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 24px;
  }
  .stat {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px 20px;
    flex: 1;
    min-width: 140px;
  }
  .stat-label { font-size: .75rem; text-transform: uppercase; color: var(--muted); letter-spacing: .05em; }
  .stat-value { font-size: 1.3rem; font-weight: 700; margin-top: 4px; }
  .stat-value.green { color: var(--green); }
  .stat-value.red { color: var(--red); }
  .stat-value.cyan { color: var(--cyan); }
  .stat-value.yellow { color: var(--yellow); }
  .section-title {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 12px;
  }
  .sys-table {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 24px;
  }
  .sys-table th, .sys-table td {
    padding: 10px 16px;
    text-align: left;
    border-bottom: 1px solid var(--border);
    font-size: .9rem;
  }
  .sys-table th { color: var(--muted); font-weight: 500; width: 180px; }
  .sys-table tr:last-child td, .sys-table tr:last-child th { border-bottom: none; }
  .ok { color: var(--green); }
  .err { color: var(--red); }
  footer { text-align: center; color: var(--muted); font-size: .8rem; margin-top: 32px; }
  .refresh-note { text-align: right; font-size: .8rem; color: var(--muted); margin-bottom: 8px; }
</style>
</head>
<body>

<h1>🦙 LLM Quickstart</h1>
<p class="subtitle">Dashboard — monitor and manage your local LLM projects</p>

<div class="stats" id="stats">
  <div class="stat"><div class="stat-label">Projects</div><div class="stat-value cyan" id="total-projects">—</div></div>
  <div class="stat"><div class="stat-label">Running</div><div class="stat-value green" id="running-projects">—</div></div>
  <div class="stat"><div class="stat-label">Total RAM</div><div class="stat-value yellow" id="total-ram">—</div></div>
  <div class="stat"><div class="stat-label">CUDA</div><div class="stat-value" id="cuda-status">—</div></div>
</div>

<div class="section-title">Projects</div>
<div class="grid" id="project-grid">
  <div style="color: var(--muted);">Loading...</div>
</div>

<div class="section-title">System</div>
<table class="sys-table" id="sys-table">
  <tbody>
    <tr><th>OS</th><td id="sys-os">—</td></tr>
    <tr><th>Architecture</th><td id="sys-arch">—</td></tr>
    <tr><th>Python</th><td id="sys-python">—</td></tr>
    <tr><th>RAM</th><td id="sys-ram">—</td></tr>
    <tr><th>CUDA</th><td id="sys-cuda">—</td></tr>
    <tr><th>Virtualenv</th><td id="sys-venv">—</td></tr>
    <tr><th>WSL</th><td id="sys-wsl">—</td></tr>
    <tr><th>Docker</th><td id="sys-docker">—</td></tr>
  </tbody>
</table>

<footer>
  LLM Quickstart v0.1.0 &middot;
  <a href="/api/projects" style="color: var(--accent);">/api/projects</a> &middot;
  <a href="/api/system" style="color: var(--accent);">/api/system</a>
</footer>

<script>
async function load() {
  try {
    const [projResp, sysResp] = await Promise.all([
      fetch('/api/projects'),
      fetch('/api/system'),
    ]);
    const projects = await projResp.json();
    const system = await sysResp.json();

    // Stats
    const running = projects.filter(p => p.running).length;
    document.getElementById('total-projects').textContent = projects.length;
    document.getElementById('running-projects').textContent = running;
    document.getElementById('total-ram').textContent = system.ram.total_gb + ' GB';

    const cudaEl = document.getElementById('cuda-status');
    if (system.cuda.available) {
      cudaEl.textContent = '✓ ' + (system.cuda.version || 'detected');
      cudaEl.className = 'stat-value ok';
    } else {
      cudaEl.textContent = '✗ Not available';
      cudaEl.className = 'stat-value err';
    }

    // Project cards
    const grid = document.getElementById('project-grid');
    grid.innerHTML = projects.map(p => {
      const statusClass = p.running ? 'status-running' : 'status-stopped';
      const statusLabel = p.running ? '● RUNNING' : '○ STOPPED';
      return `<div class="card">
        <div class="card-header">
          <span class="card-title">${p.name}</span>
          <span class="status-badge ${statusClass}">${statusLabel}</span>
        </div>
        <div class="card-desc">${escapeHtml(p.description)}</div>
        <div class="card-meta">
          <span>⭐ ${p.stars.toLocaleString()}</span>
          <span>📁 ${p.category}</span>
          ${p.pid ? '<span>🔹 PID ' + p.pid + '</span>' : ''}
        </div>
      </div>`;
    }).join('');

    // System table
    document.getElementById('sys-os').textContent = system.platform.system;
    document.getElementById('sys-arch').textContent = system.platform.arch;
    document.getElementById('sys-python').textContent = system.python.version;
    document.getElementById('sys-ram').textContent = system.ram.available_gb + ' GB / ' + system.ram.total_gb + ' GB (' + system.ram.used_percent + '%)';
    document.getElementById('sys-cuda').textContent = system.cuda.available ? '✓ ' + (system.cuda.version || 'detected') : '✗ Not available';
    document.getElementById('sys-venv').textContent = system.python.is_venv ? '✓ Yes' : '✗ No';
    document.getElementById('sys-wsl').textContent = system.platform.is_wsl ? '✓ Yes' : '✗ No';
    document.getElementById('sys-docker').textContent = system.platform.is_docker ? '✓ Yes' : '✗ No';
  } catch (e) {
    document.getElementById('project-grid').innerHTML = '<div style="color: var(--red);">Failed to load data: ' + e.message + '</div>';
  }
}

function escapeHtml(text) {
  const d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}

load();
setInterval(load, 5000);
</script>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Request handler
# ---------------------------------------------------------------------------

class _Handler(BaseHTTPRequestHandler):
    """HTTP request handler for the admin dashboard and JSON API."""

    # Shared state — set once by WebPreviewServer
    runner: ProjectRunner | None = None

    # ------------------------------------------------------------------
    def log_message(self, format: str, *args: Any) -> None:
        """Suppress default stderr logging; we keep it quiet."""
        pass

    # ------------------------------------------------------------------
    def _send_json(self, data: Any, status: int = 200) -> None:
        """Send a JSON response with standard headers."""
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html: str, status: int = 200) -> None:
        """Send an HTML response."""
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ------------------------------------------------------------------
    def do_GET(self) -> None:
        """Route incoming GET requests."""
        path = self.path.rstrip("/") or "/"

        if path == "/":
            return self._send_html(ADMIN_PAGE)

        if path == "/api/projects":
            return self._handle_api_projects()

        if path == "/api/system":
            return self._handle_api_system()

        # Fallback — 404
        self._send_json({"error": "Not found", "path": path}, 404)

    # ------------------------------------------------------------------
    def _handle_api_projects(self) -> None:
        """Build and return the projects list as JSON."""
        runner = self.runner
        running = runner.list_running() if runner else {}

        projects_list: list[dict[str, Any]] = []
        for name, info in LLM_PROJECTS.items():
            pid = running.get(name)
            projects_list.append({
                "name": name,
                "description": info.get("description", ""),
                "category": info.get("category", ""),
                "stars": info.get("stars", 0),
                "requirements": info.get("requirements", ""),
                "running": pid is not None,
                "pid": pid,
            })

        self._send_json(projects_list)

    def _handle_api_system(self) -> None:
        """Detect system information and return as JSON."""
        info: SystemInfo = detect_all()
        self._send_json({
            "python": {
                "version": info.python.version,
                "executable": info.python.executable,
                "is_venv": info.python.is_venv,
            },
            "cuda": {
                "available": info.cuda.available,
                "version": info.cuda.version,
                "cuda_cores": info.cuda.cuda_cores,
            },
            "ram": {
                "total_gb": info.ram.total_gb,
                "available_gb": info.ram.available_gb,
                "used_percent": info.ram.used_percent,
            },
            "platform": {
                "system": info.platform.system,
                "arch": info.platform.arch,
                "machine": info.platform.machine,
                "is_wsl": info.platform.is_wsl,
                "is_docker": info.platform.is_docker,
            },
        })


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

class WebPreviewServer:
    """Embedded HTTP server for the admin dashboard.

    Provides a dark-themed management UI and JSON API endpoints for
    checking project status and system information.

    Args:
        host: Bind address (default ``0.0.0.0``).
        port: TCP port (default ``8765``).
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 8765) -> None:
        self.host = host
        self.port = port
        self._server: HTTPServer | None = None
        self._thread: threading.Thread | None = None
        self._runner = ProjectRunner()

        # Wire shared state into the handler
        _Handler.runner = self._runner

    def start(self) -> None:
        """Start the HTTP server in a daemon background thread."""
        if self.is_running():
            return

        self._server = HTTPServer((self.host, self.port), _Handler)
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            daemon=True,
            name="web-preview",
        )
        self._thread.start()

    def stop(self) -> None:
        """Shut down the HTTP server."""
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
            self._thread = None

    def is_running(self) -> bool:
        """Return True if the server thread is alive."""
        return self._thread is not None and self._thread.is_alive()

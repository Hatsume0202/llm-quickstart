"""
Project runner — start, stop, monitor, and log LLM projects.

Manages subprocess lifecycles, PID files, and log capture to give the
user a simple ``llm-quickstart run <name>`` experience.
"""

import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from llm_quickstart.projects import get_project, LLM_PROJECTS


console = Console()


def _state_dir() -> Path:
    """Return the state directory (~/.llm-quickstart) creating it if needed."""
    d = Path.home() / ".llm-quickstart"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _pids_dir() -> Path:
    """Return the PIDs directory creating it if needed."""
    d = _state_dir() / "pids"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _logs_dir() -> Path:
    """Return the logs directory creating it if needed."""
    d = _state_dir() / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _projects_dir_default() -> Path:
    return Path.home() / ".llm-quickstart" / "projects"


class ProjectRunner:
    """Manage the lifecycle of a running LLM project subprocess.

    Args:
        projects_dir: Directory where projects are cloned/installed.
            Defaults to ``~/.llm-quickstart/projects/``.
    """

    def __init__(self, projects_dir: str | os.PathLike | None = None) -> None:
        self.projects_dir = Path(projects_dir) if projects_dir else _projects_dir_default()

    # ------------------------------------------------------------------
    # PID helpers
    # ------------------------------------------------------------------

    def _pid_file(self, project_name: str) -> Path:
        """Return the path to the PID file for a project."""
        return _pids_dir() / f"{project_name}.pid"

    def _write_pid(self, project_name: str, pid: int) -> None:
        """Persist a PID to the project's PID file."""
        self._pid_file(project_name).write_text(str(pid))

    def _read_pid(self, project_name: str) -> int | None:
        """Read a persisted PID, or None if the file doesn't exist."""
        pf = self._pid_file(project_name)
        if not pf.exists():
            return None
        try:
            return int(pf.read_text().strip())
        except (ValueError, OSError):
            return None

    def _remove_pid(self, project_name: str) -> None:
        """Remove the PID file for a project."""
        self._pid_file(project_name).unlink(missing_ok=True)

    def _log_path(self, project_name: str) -> Path:
        """Return the log file path for a project."""
        return _logs_dir() / f"{project_name}.log"

    def _append_log(self, project_name: str, line: str) -> None:
        """Append a line to the project's log file."""
        from datetime import datetime

        log = self._log_path(project_name)
        timestamp = datetime.now().isoformat(timespec="seconds")
        try:
            with open(log, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {line}\n")
        except OSError:
            pass

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start_project(self, project_name: str) -> bool:
        """Start a project's run command as a background subprocess.

        The run command is taken from the project registry.  stdout and
        stderr are captured to ``~/.llm-quickstart/logs/<name>.log``.

        Args:
            project_name: Name of the project to start.

        Returns:
            True if the process was started, False otherwise.
        """
        project = get_project(project_name)
        if project is None:
            console.print(f"[red]Unknown project: {project_name}[/red]")
            return False

        # Already running?
        if self.get_status(project_name):
            console.print(f"[yellow]{project_name} is already running.[/yellow]")
            return True

        run_cmd = project.get("run_cmd", "")
        if not run_cmd:
            console.print(f"[red]No run command defined for {project_name}[/red]")
            return False

        console.print(f"[bold]Starting [cyan]{project_name}[/cyan] ...[/bold]")

        log_file = open(self._log_path(project_name), "a", encoding="utf-8")
        try:
            proc = subprocess.Popen(
                run_cmd.split(),
                stdout=log_file,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                cwd=str(self.projects_dir / project_name) if (self.projects_dir / project_name).exists() else None,
            )
        except FileNotFoundError:
            console.print(
                f"[red]Command not found:[/red] {run_cmd}\n"
                f"  Make sure the project is installed and the command is on your PATH."
            )
            log_file.close()
            return False

        self._write_pid(project_name, proc.pid)
        self._append_log(project_name, f"STARTED (PID {proc.pid}): {run_cmd}")
        console.print(f"[green]✓[/green] Started [cyan]{project_name}[/cyan] (PID {proc.pid})")
        return True

    def stop_project(self, project_name: str) -> bool:
        """Stop a running project by sending SIGTERM (then SIGKILL after 5 s).

        Args:
            project_name: Name of the project to stop.

        Returns:
            True if the process was stopped (or wasn't running).
        """
        pid = self._read_pid(project_name)
        if pid is None:
            console.print(f"[yellow]{project_name} is not running.[/yellow]")
            return True

        console.print(f"[bold]Stopping [cyan]{project_name}[/cyan] (PID {pid}) ...[/bold]")

        try:
            os.kill(pid, signal.SIGTERM)
            # Give it 5 seconds to shut down gracefully
            for _ in range(5):
                time.sleep(1)
                try:
                    os.kill(pid, 0)  # still alive?
                except ProcessLookupError:
                    break
            else:
                # Force kill
                os.kill(pid, signal.SIGKILL)
                self._append_log(project_name, f"KILLED (PID {pid}) — SIGKILL after timeout")
        except ProcessLookupError:
            pass  # already dead
        except PermissionError:
            console.print(f"[red]Permission denied to stop PID {pid}[/red]")
            return False

        self._remove_pid(project_name)
        self._append_log(project_name, "STOPPED")
        console.print(f"[green]✓[/green] Stopped [cyan]{project_name}[/cyan]")
        return True

    def get_status(self, project_name: str) -> bool:
        """Check whether a project's process is currently running.

        Args:
            project_name: Name of the project.

        Returns:
            True if the process is alive, False otherwise.
        """
        pid = self._read_pid(project_name)
        if pid is None:
            return False
        try:
            os.kill(pid, 0)  # check existence without sending signal
            return True
        except (ProcessLookupError, PermissionError):
            self._remove_pid(project_name)
            return False

    def get_logs(self, project_name: str, lines: int = 50) -> list[str]:
        """Return the last N lines of a project's log file.

        Args:
            project_name: Name of the project.
            lines: Number of lines to return from the end (default 50).

        Returns:
            List of log lines, newest last.  Empty if no log exists.
        """
        log_path = self._log_path(project_name)
        if not log_path.exists():
            return []

        try:
            with open(log_path, "r", encoding="utf-8") as f:
                all_lines = f.readlines()
            return [l.rstrip("\n") for l in all_lines[-lines:]]
        except OSError:
            return []

    def list_running(self) -> dict[str, int]:
        """List all projects whose PID files point to a live process.

        Returns:
            Mapping of project name to PID for all running projects.
        """
        running: dict[str, int] = {}
        for pid_file in _pids_dir().iterdir():
            if pid_file.suffix != ".pid":
                continue
            name = pid_file.stem
            pid = self._read_pid(name)
            if pid is not None:
                try:
                    os.kill(pid, 0)
                    running[name] = pid
                except (ProcessLookupError, PermissionError):
                    self._remove_pid(name)
        return running

    def status_table(self) -> Table:
        """Build a rich Table summarising the status of every project.

        Returns:
            A ``rich.table.Table`` ready to be printed.
        """
        table = Table(title="Project Status", box=None)
        table.add_column("Project", style="cyan", no_wrap=True)
        table.add_column("Status", style="bold")
        table.add_column("PID", justify="right")
        table.add_column("Category")

        running = self.list_running()

        for name, info in LLM_PROJECTS.items():
            pid = running.get(name)
            status_text = Text("RUNNING", style="green") if pid else Text("STOPPED", style="dim")
            table.add_row(name, status_text, str(pid or "—"), info["category"])

        return table

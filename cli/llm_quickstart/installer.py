"""
Project installer — clone repositories and install dependencies.

Supports dry-run mode for previewing operations without making changes,
and uses rich progress bars for user feedback.
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.panel import Panel

from llm_quickstart.detector import SystemInfo
from llm_quickstart.projects import LLM_PROJECTS, get_project


console = Console()


def _projects_dir_default() -> Path:
    """Return the default projects directory under the user's home."""
    return Path.home() / ".llm-quickstart" / "projects"


def _state_dir() -> Path:
    """Return the state directory (~/.llm-quickstart) creating it if needed."""
    d = Path.home() / ".llm-quickstart"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _logs_dir() -> Path:
    """Return the logs directory creating it if needed."""
    d = _state_dir() / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d


class ProjectInstaller:
    """Install and configure LLM projects.

    Handles cloning (or pip-installing) the project and its dependencies.
    All destructive operations are skipped when ``dry_run=True``.

    Args:
        projects_dir: Target directory for cloned repositories.
            Defaults to ``~/.llm-quickstart/projects/``.
        dry_run: When True, log what would be done without executing.
    """

    def __init__(self, projects_dir: str | os.PathLike | None = None, dry_run: bool = False) -> None:
        self.projects_dir = Path(projects_dir) if projects_dir else _projects_dir_default()
        self.dry_run = dry_run
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _project_path(self, name: str) -> Path:
        """Return the expected filesystem path for a cloned project."""
        return self.projects_dir / name

    def _log_file(self, name: str) -> Path:
        """Return the log file path for a project."""
        return _logs_dir() / f"{name}.log"

    def _write_log(self, name: str, message: str) -> None:
        """Append a timestamped line to the project's log file."""
        from datetime import datetime

        log_path = self._log_file(name)
        timestamp = datetime.now().isoformat(timespec="seconds")
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {message}\n")
        except OSError:
            pass

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def check_requirements(self, project_name: str, system_info: SystemInfo) -> list[str]:
        """Check whether the system meets the project's requirements.

        Args:
            project_name: Name of the project to check.
            system_info: A ``SystemInfo`` object from ``detector.detect_all()``.

        Returns:
            A list of unmet requirement descriptions. Empty means all clear.
        """
        project = get_project(project_name)
        if project is None:
            return [f"Unknown project: {project_name}"]

        issues: list[str] = []
        req_text = project.get("requirements", "").lower()

        # RAM check — parse the numeric requirement
        import re as _re
        ram_match = _re.search(r"ram\s*>=\s*(\d+)\s*gb", req_text)
        if ram_match:
            needed = int(ram_match.group(1))
            if system_info.ram.total_gb < needed:
                issues.append(
                    f"RAM: need at least {needed} GB, found {system_info.ram.total_gb:.1f} GB"
                )

        # CUDA check
        if "cuda" in req_text and not system_info.cuda.available:
            issues.append("CUDA GPU required but not detected")

        return issues

    def clone_project(self, project_name: str) -> bool:
        """Clone or install a project.

        For pip-installable projects (install_cmd starts with ``pip install``),
        runs the pip command. Otherwise attempts a ``git clone``.

        Args:
            project_name: Name of the project to clone/install.

        Returns:
            True on success, False on failure.
        """
        project = get_project(project_name)
        if project is None:
            console.print(f"[red]Unknown project: {project_name}[/red]")
            return False

        target = self._project_path(project_name)
        install_cmd = project["install_cmd"]

        # pip-installable projects
        if install_cmd.startswith("pip install"):
            if self.dry_run:
                console.print(f"[yellow]Would run:[/yellow] {install_cmd}")
                return True

            console.print(f"[bold]Installing [cyan]{project_name}[/cyan] via pip ...[/bold]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TimeElapsedColumn(),
                console=console,
            ) as progress:
                task = progress.add_task(f"Installing {project_name}...", total=None)
                try:
                    result = subprocess.run(
                        install_cmd.split(),
                        capture_output=True,
                        text=True,
                        timeout=600,
                    )
                    progress.update(task, completed=True)
                    if result.returncode != 0:
                        console.print(f"[red]Installation failed:[/red]\n{result.stderr.strip()}")
                        self._write_log(project_name, f"INSTALL FAILED: {result.stderr.strip()}")
                        return False
                    self._write_log(project_name, "INSTALL OK (pip)")
                    console.print("[green]✓[/green] Installed successfully.")
                    return True
                except subprocess.TimeoutExpired:
                    console.print("[red]Installation timed out (10 min)[/red]")
                    self._write_log(project_name, "INSTALL TIMEOUT")
                    return False

        # git clone
        repo_url = project.get("repo", "")
        if not repo_url:
            console.print(f"[red]No repository URL for {project_name}[/red]")
            return False

        if self.dry_run:
            console.print(f"[yellow]Would clone:[/yellow] {repo_url} -> {target}")
            return True

        if target.exists():
            console.print(f"[yellow]Already cloned at {target}. Pulling latest...[/yellow]")
            return self._git_pull(target)

        console.print(f"[bold]Cloning [cyan]{project_name}[/cyan] ...[/bold]")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"Cloning {project_name}...", total=None)
            try:
                result = subprocess.run(
                    ["git", "clone", "--depth", "1", repo_url, str(target)],
                    capture_output=True,
                    text=True,
                    timeout=300,
                )
                progress.update(task, completed=True)
                if result.returncode != 0:
                    console.print(f"[red]Clone failed:[/red]\n{result.stderr.strip()}")
                    self._write_log(project_name, f"CLONE FAILED: {result.stderr.strip()}")
                    return False
                self._write_log(project_name, f"CLONE OK from {repo_url}")
                console.print("[green]✓[/green] Cloned successfully.")
                return True
            except subprocess.TimeoutExpired:
                console.print("[red]Clone timed out (5 min)[/red]")
                self._write_log(project_name, "CLONE TIMEOUT")
                return False

    def _git_pull(self, target: Path) -> bool:
        """Pull the latest changes in an existing clone."""
        try:
            result = subprocess.run(
                ["git", "-C", str(target), "pull", "--ff-only"],
                capture_output=True, text=True, timeout=120,
            )
            if result.returncode == 0:
                console.print("[green]✓[/green] Updated to latest.")
                return True
            console.print(f"[yellow]Pull had issues:[/yellow] {result.stderr.strip()}")
            return False
        except subprocess.TimeoutExpired:
            console.print("[red]Pull timed out[/red]")
            return False

    def install_dependencies(self, project_name: str) -> bool:
        """Install project-specific Python dependencies.

        For cloned projects this runs ``pip install -r requirements.txt``
        if the file exists.  Pip-installed projects are already covered
        by ``clone_project``.

        Args:
            project_name: Name of the project.

        Returns:
            True on success, False on failure.
        """
        project = get_project(project_name)
        if project is None:
            return False

        # Already handled by pip
        if project["install_cmd"].startswith("pip install"):
            return True

        target = self._project_path(project_name)
        req_file = target / "requirements.txt"

        if not req_file.exists():
            console.print("[yellow]No requirements.txt found; nothing to do.[/yellow]")
            return True

        if self.dry_run:
            console.print(f"[yellow]Would run:[/yellow] pip install -r {req_file}")
            return True

        console.print(f"[bold]Installing dependencies for [cyan]{project_name}[/cyan] ...[/bold]")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(f"pip install -r requirements.txt...", total=None)
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-r", str(req_file)],
                    capture_output=True, text=True, timeout=600,
                )
                progress.update(task, completed=True)
                if result.returncode != 0:
                    console.print(f"[red]Dependency installation failed:[/red]\n{result.stderr.strip()}")
                    self._write_log(project_name, f"DEPS FAILED: {result.stderr.strip()}")
                    return False
                self._write_log(project_name, "DEPS OK")
                console.print("[green]✓[/green] Dependencies installed.")
                return True
            except subprocess.TimeoutExpired:
                console.print("[red]Dependency installation timed out[/red]")
                self._write_log(project_name, "DEPS TIMEOUT")
                return False

    def install_all(self) -> dict[str, bool]:
        """Install all registered projects.

        Returns:
            Mapping of project name to success boolean.
        """
        results: dict[str, bool] = {}
        for name in LLM_PROJECTS:
            ok = self.clone_project(name)
            if ok:
                ok = self.install_dependencies(name)
            results[name] = ok
        return results

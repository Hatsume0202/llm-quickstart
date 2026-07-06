"""
CLI entry point — click-based command-line interface for llm-quickstart.

Every command uses rich for pretty output (tables, panels, progress bars,
coloured text).  The tool is designed to be user-friendly with helpful
error messages and a consistent style.
"""

import sys
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from llm_quickstart import __version__
from llm_quickstart.detector import detect_all, format_detection_report
from llm_quickstart.installer import ProjectInstaller
from llm_quickstart.projects import LLM_PROJECTS, get_project, list_projects_by_category
from llm_quickstart.runner import ProjectRunner
from llm_quickstart.web_preview import WebPreviewServer


console = Console()


# ======================================================================
# Global context
# ======================================================================

class CLIContext:
    """State held in the click context object."""

    def __init__(self, dry_run: bool = False, verbose: bool = False) -> None:
        self.dry_run = dry_run
        self.verbose = verbose
        self.installer = ProjectInstaller(dry_run=dry_run)
        self.runner = ProjectRunner()


pass_ctx = click.make_pass_decorator(CLIContext, ensure=True)


# ======================================================================
# Group
# ======================================================================

@click.group(invoke_without_command=False)
@click.option("--dry-run", is_flag=True, help="Show what would be done without making changes")
@click.option("--verbose", is_flag=True, help="Print detailed output")
@click.version_option(__version__, "--version", "-V", prog_name="llm-quickstart")
@click.pass_context
def cli(ctx: click.Context, dry_run: bool, verbose: bool) -> None:
    """🦙 LLM Quickstart — one-click setup and run for popular LLM projects.

    Discover, install, and run open-source LLM tools with minimal friction.
    """
    ctx.obj = CLIContext(dry_run=dry_run, verbose=verbose)


# ======================================================================
# Commands
# ======================================================================

@cli.command()
def list() -> None:
    """List all supported projects grouped by category."""
    grouped = list_projects_by_category()

    for category, projects in grouped.items():
        table = Table(
            title=category,
            title_style="bold cyan",
            box=box.SIMPLE,
            header_style="bold",
        )
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Description")
        table.add_column("Stars", justify="right")
        table.add_column("Requirements")

        for proj in projects:
            stars_str = f"⭐ {proj['stars']:,}" if proj.get("stars") else "—"
            table.add_row(
                proj["name"],
                proj.get("description", "")[:80],
                stars_str,
                proj.get("requirements", "—"),
            )

        console.print(table)
        console.print()


@cli.command()
@click.argument("project")
def info(project: str) -> None:
    """Show detailed information about a project."""
    proj = get_project(project)
    if proj is None:
        console.print(f"[red]Unknown project:[/red] {project}")
        console.print("Run [bold]llm-quickstart list[/bold] to see available projects.")
        sys.exit(1)

    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold cyan")
    grid.add_column()

    grid.add_row("Name", proj["name"])
    grid.add_row("Description", proj.get("description", ""))
    grid.add_row("Category", proj.get("category", ""))
    grid.add_row("Stars", f"⭐ {proj.get('stars', 0):,}")
    grid.add_row("Repository", proj.get("repo", "—"))
    grid.add_row("Requirements", proj.get("requirements", ""))
    grid.add_row("Install", f"[dim]{proj.get('install_cmd', '—')}[/dim]")
    grid.add_row("Run", f"[dim]{proj.get('run_cmd', '—')}[/dim]")

    console.print(Panel(grid, title=f"[bold]{proj['name']}[/bold]", border_style="cyan"))


@cli.command()
def detect() -> None:
    """Detect and display system environment information."""
    click.echo("🔍 Detecting system environment...")
    info = detect_all()
    format_detection_report(info)


@cli.command()
@click.argument("project")
@click.pass_context
def install(ctx: click.Context, project: str) -> None:
    """Install a project (clone repo or pip install)."""
    ctx_obj: CLIContext = ctx.obj

    proj = get_project(project)
    if proj is None:
        console.print(f"[red]Unknown project:[/red] {project}")
        sys.exit(1)

    # Check system requirements first
    if not ctx_obj.dry_run:
        click.echo(f"🔍 Checking system requirements for [cyan]{project}[/cyan] ...")
        system_info = detect_all()
        issues = ctx_obj.installer.check_requirements(project, system_info)
        if issues:
            console.print("[yellow]Potential issues detected:[/yellow]")
            for issue in issues:
                console.print(f"  [yellow]⚠[/yellow] {issue}")
            if not click.confirm("Continue anyway?"):
                console.print("[dim]Installation cancelled.[/dim]")
                sys.exit(0)

    click.echo(f"📦 Installing [cyan]{project}[/cyan] ...")
    ok = ctx_obj.installer.clone_project(project)
    if ok:
        ok = ctx_obj.installer.install_dependencies(project)

    if not ok:
        sys.exit(1)

    console.print(f"\n[green]✓[/green] [bold]{project}[/bold] installed successfully!")
    console.print(f"  Run [bold]llm-quickstart run {project}[/bold] to start it.")


@cli.command()
@click.argument("project")
@click.pass_context
def run(ctx: click.Context, project: str) -> None:
    """Start a project as a background process."""
    ctx_obj: CLIContext = ctx.obj

    if get_project(project) is None:
        console.print(f"[red]Unknown project:[/red] {project}")
        sys.exit(1)

    ok = ctx_obj.runner.start_project(project)
    if not ok:
        sys.exit(1)

    console.print(f"\n[green]✓[/green] [cyan]{project}[/cyan] is running in the background.")
    console.print(f"  Use [bold]llm-quickstart status {project}[/bold] to check.")
    console.print(f"  Use [bold]llm-quickstart logs {project}[/bold] to view output.")
    console.print(f"  Use [bold]llm-quickstart stop {project}[/bold] to stop it.")


@cli.command()
@click.argument("project")
@click.pass_context
def stop(ctx: click.Context, project: str) -> None:
    """Stop a running project."""
    ctx_obj: CLIContext = ctx.obj
    ok = ctx_obj.runner.stop_project(project)
    if not ok:
        sys.exit(1)


@cli.command()
@click.argument("project", required=False)
@click.pass_context
def status(ctx: click.Context, project: Optional[str] = None) -> None:
    """Show the running status of projects.

    If PROJECT is given, show detailed status for that project only.
    Otherwise show a table of all projects.
    """
    ctx_obj: CLIContext = ctx.obj

    if project:
        proj = get_project(project)
        if proj is None:
            console.print(f"[red]Unknown project:[/red] {project}")
            sys.exit(1)

        running = ctx_obj.runner.get_status(project)
        pid = ctx_obj.runner._read_pid(project)  # noqa

        grid = Table.grid(padding=(0, 2))
        grid.add_column(style="bold cyan")
        grid.add_column()

        status_text = Text("RUNNING", style="green") if running else Text("STOPPED", style="dim")
        grid.add_row("Project", project)
        grid.add_row("Status", status_text)
        grid.add_row("PID", str(pid or "—"))

        logs = ctx_obj.runner.get_logs(project, lines=5)
        if logs:
            grid.add_row("Recent logs", "\n".join(logs[-3:]))

        console.print(Panel(grid, title=f"[bold]{project}[/bold] status", border_style="cyan"))
    else:
        table = ctx_obj.runner.status_table()
        console.print(table)


@cli.command()
@click.argument("project")
@click.option("--lines", "-n", default=50, show_default=True, help="Number of log lines")
def logs(project: str, lines: int) -> None:
    """Show recent log output from a project."""
    if get_project(project) is None:
        console.print(f"[red]Unknown project:[/red] {project}")
        sys.exit(1)

    runner = ProjectRunner()
    entries = runner.get_logs(project, lines=lines)

    if not entries:
        console.print(f"[yellow]No log entries for {project} yet.[/yellow]")
        return

    console.print(f"[bold]Last {len(entries)} log lines for [cyan]{project}[/cyan]:[/bold]\n")
    for line in entries:
        console.print(f"  {line}")


@cli.command()
@click.option("--host", default="0.0.0.0", show_default=True, help="Bind address")
@click.option("--port", "-p", default=8765, show_default=True, help="HTTP port")
def web(host: str, port: int) -> None:
    """Start the web preview dashboard.

    Opens an embedded HTTP server with a dark-themed admin UI and
    JSON API endpoints.
    """
    server = WebPreviewServer(host=host, port=port)
    server.start()

    url = f"http://localhost:{port}" if host == "0.0.0.0" else f"http://{host}:{port}"
    console.print(f"[green]✓[/green] Web dashboard started at [bold][link={url}]{url}[/link][/bold]")
    console.print("  API endpoints:")
    console.print(f"    [cyan]{url}/api/projects[/cyan] — project status JSON")
    console.print(f"    [cyan]{url}/api/system[/cyan] — system info JSON")
    console.print("\n[dim]Press Ctrl+C to stop the server.[/dim]")

    try:
        import time
        while server.is_running():
            time.sleep(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Shutting down...[/yellow]")
    finally:
        server.stop()
        console.print("[green]Server stopped.[/green]")


@cli.command()
@click.argument("project")
@click.pass_context
def quick(ctx: click.Context, project: str) -> None:
    """One-click experience: detect + install + run + preview.

    Runs the full lifecycle for a project in sequence, giving the user
    a chance to review the system report before proceeding.
    """
    ctx_obj: CLIContext = ctx.obj

    proj = get_project(project)
    if proj is None:
        console.print(f"[red]Unknown project:[/red] {project}")
        console.print("Run [bold]llm-quickstart list[/bold] to see available projects.")
        sys.exit(1)

    console.print(f"[bold]🦙 LLM Quickstart — one-click: {project}[/bold]\n")

    # Step 1 — Detect
    console.print("[bold]Step 1:[/bold] Detecting system...")
    system_info = detect_all()
    format_detection_report(system_info)

    # Step 2 — Install
    console.print(f"\n[bold]Step 2:[/bold] Installing [cyan]{project}[/cyan] ...")
    issues = ctx_obj.installer.check_requirements(project, system_info)
    if issues:
        console.print("[yellow]⚠ Potential issues:[/yellow]")
        for issue in issues:
            console.print(f"  [yellow]•[/yellow] {issue}")

    ok = ctx_obj.installer.clone_project(project)
    if not ok:
        sys.exit(1)

    ok = ctx_obj.installer.install_dependencies(project)
    if not ok:
        sys.exit(1)

    # Step 3 — Run
    console.print(f"\n[bold]Step 3:[/bold] Starting [cyan]{project}[/cyan] ...")
    ok = ctx_obj.runner.start_project(project)
    if not ok:
        sys.exit(1)

    # Step 4 — Web preview
    console.print(f"\n[bold]Step 4:[/bold] Starting web dashboard ...")
    server = WebPreviewServer()
    server.start()
    url = "http://localhost:8765"
    console.print(f"  [green]✓[/green] Dashboard at [bold][link={url}]{url}[/link][/bold]")

    console.print(f"\n[green]✓[/green] [bold]{project}[/bold] is ready!")
    console.print(f"  Status:  [bold]llm-quickstart status {project}[/bold]")
    console.print(f"  Logs:    [bold]llm-quickstart logs {project}[/bold]")
    console.print(f"  Stop:    [bold]llm-quickstart stop {project}[/bold]")
    console.print(f"  Web:     [bold]{url}[/bold]")


# ======================================================================
# Entry point
# ======================================================================

if __name__ == "__main__":
    cli()

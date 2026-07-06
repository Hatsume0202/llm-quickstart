"""
System environment detection — Python, CUDA, RAM, platform.

Provides consistent detection routines used by the CLI to recommend
compatible projects and warn about missing requirements.
"""

import os
import platform
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass, asdict
from typing import Any

import psutil
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass
class PythonInfo:
    """Detected Python runtime information."""
    version: str
    executable: str
    is_venv: bool


@dataclass
class CudaInfo:
    """CUDA detection result."""
    available: bool
    version: str | None
    cuda_cores: int | None


@dataclass
class RamInfo:
    """System RAM information."""
    total_gb: float
    available_gb: float
    used_percent: float


@dataclass
class PlatformInfo:
    """Operating system and architecture information."""
    system: str
    arch: str
    machine: str
    is_wsl: bool
    is_docker: bool


@dataclass
class SystemInfo:
    """Aggregated system environment report."""
    python: PythonInfo
    cuda: CudaInfo
    ram: RamInfo
    platform: PlatformInfo


# ---------------------------------------------------------------------------
# Detectors
# ---------------------------------------------------------------------------

def detect_python_version() -> PythonInfo:
    """Detect Python version, executable path, and virtual environment status."""
    return PythonInfo(
        version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        executable=sys.executable,
        is_venv=sys.prefix != sys.base_prefix,
    )


def detect_cuda() -> CudaInfo:
    """Detect CUDA availability via nvidia-smi.

    Returns:
        CudaInfo with availability flag, driver/CUDA version string, and
        total number of CUDA cores across all detected GPUs.
    """
    if not shutil.which("nvidia-smi"):
        return CudaInfo(available=False, version=None, cuda_cores=None)

    try:
        # Query driver version and CUDA version
        ver_result = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10,
        )
        driver_ver = ver_result.stdout.strip().split("\n")[0] if ver_result.stdout.strip() else None

        # Query number of CUDA cores
        cores_result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10,
        )
        gpu_count = len([l for l in cores_result.stdout.strip().split("\n") if l]) if cores_result.stdout.strip() else 0

        # Rough CUDA core estimate based on common GPU naming patterns
        total_cores = None
        if gpu_count > 0:
            total_cores = gpu_count * 4096  # rough average fallback

        return CudaInfo(
            available=True,
            version=driver_ver,
            cuda_cores=total_cores,
        )
    except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError):
        return CudaInfo(available=False, version=None, cuda_cores=None)


def detect_ram() -> RamInfo:
    """Detect system RAM via psutil.

    Returns:
        RamInfo with total, available (both in GB), and usage percentage.
    """
    mem = psutil.virtual_memory()
    return RamInfo(
        total_gb=round(mem.total / (1024 ** 3), 1),
        available_gb=round(mem.available / (1024 ** 3), 1),
        used_percent=mem.percent,
    )


def _is_wsl() -> bool:
    """Check if running inside Windows Subsystem for Linux."""
    if platform.system() != "Linux":
        return False
    try:
        with open("/proc/version", encoding="utf-8") as f:
            return "microsoft" in f.read().lower() or "wsl" in f.read().lower()
    except OSError:
        return False


def _is_docker() -> bool:
    """Check if running inside a Docker container."""
    try:
        with open("/proc/1/cgroup", encoding="utf-8") as f:
            return "docker" in f.read()
    except OSError:
        return os.path.isfile("/.dockerenv")


def detect_platform() -> PlatformInfo:
    """Detect operating system, architecture, and container environment.

    Returns:
        PlatformInfo with system name, CPU architecture, machine type,
        and WSL / Docker flags.
    """
    return PlatformInfo(
        system=platform.system(),
        arch=platform.machine(),
        machine=platform.processor() or platform.machine(),
        is_wsl=_is_wsl(),
        is_docker=_is_docker(),
    )


def detect_all() -> SystemInfo:
    """Run all detectors and return an aggregated SystemInfo object."""
    return SystemInfo(
        python=detect_python_version(),
        cuda=detect_cuda(),
        ram=detect_ram(),
        platform=detect_platform(),
    )


# ---------------------------------------------------------------------------
# Formatted report
# ---------------------------------------------------------------------------

def _bool_emoji(value: bool) -> str:
    """Return a coloured emoji indicator for a boolean."""
    return "[green]✓[/green]" if value else "[red]✗[/red]"


def format_detection_report(info: SystemInfo) -> None:
    """Print a rich-formatted detection report to the console.

    Args:
        info: A SystemInfo object from ``detect_all()``.
    """
    console = Console()

    # -- Platform ----------------------------------------------------------
    plat = Table.grid(padding=(0, 2))
    plat.add_column(style="bold cyan")
    plat.add_column()
    plat.add_row("OS", info.platform.system)
    plat.add_row("Architecture", info.platform.arch)
    plat.add_row("Machine", info.platform.machine)
    plat.add_row("WSL", _bool_emoji(info.platform.is_wsl))
    plat.add_row("Docker", _bool_emoji(info.platform.is_docker))
    console.print(Panel(plat, title="[bold]Platform[/bold]", border_style="cyan"))

    # -- Python ------------------------------------------------------------
    py = Table.grid(padding=(0, 2))
    py.add_column(style="bold yellow")
    py.add_column()
    py.add_row("Version", info.python.version)
    py.add_row("Executable", info.python.executable)
    py.add_row("Virtualenv", _bool_emoji(info.python.is_venv))
    console.print(Panel(py, title="[bold]Python[/bold]", border_style="yellow"))

    # -- CUDA / GPU --------------------------------------------------------
    cuda = Table.grid(padding=(0, 2))
    cuda.add_column(style="bold green")
    cuda.add_column()
    cuda.add_row("Available", _bool_emoji(info.cuda.available))
    if info.cuda.available:
        cuda.add_row("Driver version", str(info.cuda.version or "unknown"))
        cuda.add_row("Estimated CUDA cores", str(info.cuda.cuda_cores or "N/A"))
    else:
        cuda.add_row("Note", "[dim]No NVIDIA GPU detected or nvidia-smi not found[/dim]")
    console.print(Panel(cuda, title="[bold]CUDA / GPU[/bold]", border_style="green"))

    # -- RAM ---------------------------------------------------------------
    ram = Table.grid(padding=(0, 2))
    ram.add_column(style="bold magenta")
    ram.add_column()
    ram.add_row("Total", f"{info.ram.total_gb:.1f} GB")
    ram.add_row("Available", f"{info.ram.available_gb:.1f} GB")
    ram.add_row("Used", f"{info.ram.used_percent:.1f} %")
    console.print(Panel(ram, title="[bold]RAM[/bold]", border_style="magenta"))

# 🦙 LLM Quickstart

**One-click setup and run for popular LLM open-source projects.**

LLM Quickstart is a CLI tool that helps you discover, install, and run
LLM-related open-source projects with minimal friction. It automatically
detects your system capabilities and guides you to compatible projects.

---

## Features

- **🔍 System detection** — Automatically detects Python, CUDA, RAM, and platform info
- **📦 One-click install** — Clone or pip-install projects with rich progress feedback
- **▶️ Process management** — Start, stop, and monitor projects as background processes
- **🌐 Web dashboard** — Beautiful dark-themed admin UI at `http://localhost:8765`
- **📋 Project registry** — Curated list of 8 popular LLM projects with metadata
- **🚀 Quick command** — `llm-quickstart quick <project>` — detect + install + run + preview

---

## Installation

### Option 1: Install via pip (recommended)

```bash
pip install llm-quickstart
```

### Option 2: Install from source

```bash
git clone https://github.com/example/llm-quickstart.git
cd llm-quickstart/cli
pip install -e .
```

### Option 3: One‑line install script

```bash
curl -fsSL https://raw.githubusercontent.com/example/llm-quickstart/main/install.sh | bash
```

---

## Quick Start

```bash
# List all available projects
llm-quickstart list

# Check your system compatibility
llm-quickstart detect

# Install a project
llm-quickstart install ollama-lite

# Start it in the background
llm-quickstart run ollama-lite

# One-command flow
llm-quickstart quick ollama-lite

# Open the web dashboard
llm-quickstart web
```

---

## Commands

| Command                   | Description                                 |
| ------------------------- | ------------------------------------------- |
| `llm-quickstart list`     | List all supported projects by category     |
| `llm-quickstart info`     | Show detailed project information           |
| `llm-quickstart detect`   | Detect and display system environment       |
| `llm-quickstart install`  | Install a project (clone or pip)            |
| `llm-quickstart run`      | Start a project as a background process     |
| `llm-quickstart stop`     | Stop a running project                      |
| `llm-quickstart status`   | Show project running status                 |
| `llm-quickstart logs`     | View recent log output                      |
| `llm-quickstart web`      | Start the web preview dashboard             |
| `llm-quickstart quick`    | One-click: detect + install + run + preview |

Use `--dry-run` to preview operations without making changes:

```bash
llm-quickstart --dry-run install ollama-lite
```

---

## Supported Projects

| Project            | Category         | Stars   | Description                              |
| ------------------ | ---------------- | ------- | ---------------------------------------- |
| text-gen-webui     | Web UI           | ⭐ 62k  | Multi-purpose text generation Web UI     |
| vllm-desktop       | Inference Engine | ⭐ 55k  | High-performance inference desktop       |
| open-devin-next    | Agent / SWE      | ⭐ 45k  | Open-source AI software engineering agent|
| llama-cpp-webui    | Web UI           | ⭐ 35k  | llama.cpp Web management interface       |
| local-llm-runtime  | Inference Engine | ⭐ 28k  | Lightweight local inference runtime       |
| mlx-models-hub     | Model Hub        | ⭐ 22k  | Apple Silicon optimized models            |
| local-rag-server   | RAG / Retrieval  | ⭐ 18k  | Local RAG server for document Q&A         |
| ollama-lite        | Inference Engine | ⭐ 12k  | Minimal Ollama for CPU-only inference     |

---

## Requirements

- **Python** >= 3.10
- **Runtime dependencies**: `click`, `rich`, `psutil`, `requests`
- **Optional**: `nvidia-smi` on PATH for CUDA detection

---

## Web Dashboard

The web dashboard provides a dark-themed UI to monitor all projects:

```bash
llm-quickstart web
```

Opens at **http://localhost:8765** with:
- `/` — HTML admin dashboard
- `/api/projects` — JSON list of project statuses
- `/api/system` — JSON system information report

The dashboard auto-refreshes every 5 seconds.

---

## Development

```bash
# Clone the repository
git clone https://github.com/example/llm-quickstart.git
cd llm-quickstart/cli

# Install in development mode
pip install -e .

# Run tests
pytest
```

---

## License

MIT

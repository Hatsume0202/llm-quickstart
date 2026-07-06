"""
Project registry — known LLM open-source projects metadata.

Each entry stores the information needed for detection, installation,
and launch so the rest of the tool stays generic.
"""

from typing import TypedDict


class ProjectInfo(TypedDict, total=False):
    """Schema for a single LLM project entry."""

    name: str
    description: str
    repo: str
    category: str
    stars: int
    requirements: str
    install_cmd: str
    run_cmd: str


LLM_PROJECTS: dict[str, ProjectInfo] = {
    "local-llm-runtime": {
        "name": "local-llm-runtime",
        "description": "Lightweight local large model inference runtime with GPU acceleration and CPU fallback",
        "repo": "https://github.com/local-llm/local-llm-runtime",
        "category": "Inference Engine",
        "stars": 28000,
        "requirements": "RAM >= 8 GB, Python >= 3.10",
        "install_cmd": "pip install local-llm-runtime",
        "run_cmd": "local-llm-runtime serve --port 8080",
    },
    "open-devin-next": {
        "name": "open-devin-next",
        "description": "Open-source AI software engineering agent that writes code autonomously",
        "repo": "https://github.com/OpenDevin/open-devin-next",
        "category": "Agent / SWE",
        "stars": 45000,
        "requirements": "RAM >= 16 GB, Python >= 3.11, Docker (recommended)",
        "install_cmd": "pip install open-devin-next",
        "run_cmd": "opendevin",
    },
    "ollama-lite": {
        "name": "ollama-lite",
        "description": "Minimal Ollama variant optimized for CPU-only inference with no GPU required",
        "repo": "https://github.com/ollama/ollama-lite",
        "category": "Inference Engine",
        "stars": 12000,
        "requirements": "RAM >= 4 GB, any platform",
        "install_cmd": "pip install ollama-lite",
        "run_cmd": "ollama-lite serve",
    },
    "llama-cpp-webui": {
        "name": "llama-cpp-webui",
        "description": "Web management interface built on top of llama.cpp for GGUF model management",
        "repo": "https://github.com/ggerganov/llama-cpp-webui",
        "category": "Web UI",
        "stars": 35000,
        "requirements": "RAM >= 8 GB, CMake >= 3.20",
        "install_cmd": "pip install llama-cpp-webui",
        "run_cmd": "llama-cpp-webui --host 0.0.0.0 --port 8080",
    },
    "local-rag-server": {
        "name": "local-rag-server",
        "description": "Local RAG (Retrieval-Augmented Generation) server for document Q&A without cloud dependencies",
        "repo": "https://github.com/local-rag/local-rag-server",
        "category": "RAG / Retrieval",
        "stars": 18000,
        "requirements": "RAM >= 8 GB, Python >= 3.10",
        "install_cmd": "pip install local-rag-server",
        "run_cmd": "local-rag-server --data-dir ./documents",
    },
    "mlx-models-hub": {
        "name": "mlx-models-hub",
        "description": "Collection of MLX-optimized models for Apple Silicon with efficient inference",
        "repo": "https://github.com/mlx-community/mlx-models-hub",
        "category": "Model Hub",
        "stars": 22000,
        "requirements": "Apple Silicon (M1+), macOS >= 14.0",
        "install_cmd": "pip install mlx-models-hub",
        "run_cmd": "mlx-models-hub serve",
    },
    "vllm-desktop": {
        "name": "vllm-desktop",
        "description": "High-performance LLM inference engine desktop edition with multi-GPU support",
        "repo": "https://github.com/vllm-project/vllm-desktop",
        "category": "Inference Engine",
        "stars": 55000,
        "requirements": "RAM >= 16 GB, CUDA >= 11.8, GPU VRAM >= 8 GB",
        "install_cmd": "pip install vllm-desktop",
        "run_cmd": "vllm-desktop --model meta-llama/Llama-3.2-3B-Instruct",
    },
    "text-gen-webui": {
        "name": "text-gen-webui",
        "description": "Multi-purpose text generation Web UI supporting multiple backends and model formats",
        "repo": "https://github.com/oobabooga/text-gen-webui",
        "category": "Web UI",
        "stars": 62000,
        "requirements": "RAM >= 8 GB, Python >= 3.10",
        "install_cmd": "pip install text-gen-webui",
        "run_cmd": "python server.py --listen",
    },
}


def get_project(name: str) -> ProjectInfo | None:
    """Look up a project by name (case-insensitive)."""
    for key, info in LLM_PROJECTS.items():
        if key.lower() == name.lower():
            return info
    return None


def list_categories() -> list[str]:
    """Return the sorted unique category names."""
    return sorted({p["category"] for p in LLM_PROJECTS.values()})


def list_projects_by_category() -> dict[str, list[ProjectInfo]]:
    """Group all projects by their category."""
    grouped: dict[str, list[ProjectInfo]] = {}
    for project in LLM_PROJECTS.values():
        grouped.setdefault(project["category"], []).append(project)
    return grouped

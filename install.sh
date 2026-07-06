#!/usr/bin/env bash
# ===========================================================================
#  🦙 LLM Quickstart — One-line install script
#
#  Usage:
#    curl -fsSL https://raw.githubusercontent.com/example/llm-quickstart/main/install.sh | bash
#
#  Or run locally:
#    chmod +x install.sh && ./install.sh
#
#  This script installs Python (if missing), creates a virtual environment,
#  and installs the llm-quickstart CLI.
# ===========================================================================

set -euo pipefail

# ── Colours ────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m' # No Colour

info()  { printf "${CYAN}%s${NC}\n" "$*"; }
ok()    { printf "${GREEN}✓${NC} %s\n" "$*"; }
warn()  { printf "${YELLOW}⚠${NC} %s\n" "$*"; }
err()   { printf "${RED}✗${NC} %s\n" "$*"; }
header(){ printf "\n${BOLD}${CYAN}%s${NC}\n" "$*"; }

# ── Pre-flight checks ──────────────────────────────────────────────────────

PYTHON=""
for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        ver=$("$cmd" --version 2>&1 | grep -oP '\d+\.\d+')
        if awk "BEGIN { exit !($ver >= 3.10) }" 2>/dev/null; then
            PYTHON="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    err "Python >= 3.10 is required but not found."
    err "Install it from https://www.python.org/downloads/ and re-run this script."
    exit 1
fi

ok "Found $("$PYTHON" --version)"

# Check for pip
if ! $PYTHON -m pip --version &>/dev/null; then
    err "pip is not available for $PYTHON"
    exit 1
fi

# ── Configuration ───────────────────────────────────────────────────────────

INSTALL_DIR="${LLM_QUICKSTART_DIR:-$HOME/.llm-quickstart}"
VENV_DIR="$INSTALL_DIR/venv"
BIN_DIR="$HOME/.local/bin"
CLI_NAME="llm-quickstart"

header "🦙 LLM Quickstart — Installer"
echo ""
info "  Python:    $("$PYTHON" --version)"
info "  Install:   $INSTALL_DIR"
info "  Symlink:   $BIN_DIR/$CLI_NAME"
echo ""

# ── Create directories ─────────────────────────────────────────────────────

mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$INSTALL_DIR/projects" "$INSTALL_DIR/logs" "$INSTALL_DIR/pids"

# ── Create virtual environment ─────────────────────────────────────────────

if [ -d "$VENV_DIR" ]; then
    warn "Virtual environment already exists at $VENV_DIR"
    warn "Upgrading pip ..."
    "$VENV_DIR/bin/$PYTHON" -m pip install --quiet --upgrade pip
else
    header "Creating virtual environment ..."
    "$PYTHON" -m venv "$VENV_DIR"
    ok "Virtual environment created at $VENV_DIR"
fi

# Activate the venv for the rest of the script
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"

# ── Install the CLI ────────────────────────────────────────────────────────

header "Installing llm-quickstart ..."

# Determine the source directory (where this script is located)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLI_DIR="$SCRIPT_DIR/cli"

if [ -f "$CLI_DIR/setup.py" ] || [ -f "$CLI_DIR/pyproject.toml" ]; then
    # Local install from the cloned repo
    pip install --quiet -e "$CLI_DIR"
    ok "Installed from local source ($CLI_DIR)"
else
    # Install from PyPI
    pip install --quiet llm-quickstart
    ok "Installed from PyPI"
fi

# ── Create symlink ─────────────────────────────────────────────────────────

mkdir -p "$BIN_DIR"
if [ -f "$BIN_DIR/$CLI_NAME" ]; then
    rm -f "$BIN_DIR/$CLI_NAME"
fi
ln -s "$VENV_DIR/bin/$CLI_NAME" "$BIN_DIR/$CLI_NAME"
ok "Symlink created: $BIN_DIR/$CLI_NAME -> $VENV_DIR/bin/$CLI_NAME"

# ── PATH check ─────────────────────────────────────────────────────────────

case ":$PATH:" in
    *:"$BIN_DIR":*) ;;
    *)
        warn "$BIN_DIR is not on your PATH."
        warn "Add the following line to your ~/.bashrc or ~/.zshrc:"
        echo ""
        echo "    export PATH=\"\$PATH:$BIN_DIR\""
        echo ""
        ;;
esac

# ── Done ───────────────────────────────────────────────────────────────────

echo ""
header "✓ Installation complete!"
echo ""
ok "Run ${BOLD}llm-quickstart${NC} to get started."
echo ""
info "  ${BOLD}llm-quickstart list${NC}      — list available projects"
info "  ${BOLD}llm-quickstart detect${NC}    — check your system"
info "  ${BOLD}llm-quickstart quick <name>${NC} — one-click experience"
echo ""

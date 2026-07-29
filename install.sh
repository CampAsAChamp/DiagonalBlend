#!/usr/bin/env bash
# Install DiagonalBlend CLI via pipx so diag_blend is on PATH without activating a venv.
# 1. Verify python3 and pipx are available.
# 2. pipx install -e this repo (editable — code changes apply without reinstall).
# 3. Confirm diag_blend is reachable; print next steps if PATH needs updating.

set -euo pipefail

log_step() {
  echo "[*] $*" >&2
}

require_python() {
  # Find python3.10+ on PATH. Sets PYTHON_CMD and returns 0, or exits 1.
  local candidate
  for candidate in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
      if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
        PYTHON_CMD="$candidate"
        return 0
      fi
    fi
  done
  log_step "Error: Python 3.10+ is required but was not found."
  exit 1
}

print_pipx_install_help() {
  log_step "pipx is not installed."
  echo >&2
  echo "Install pipx, add it to PATH, restart your shell, then run ./install.sh again:" >&2
  echo >&2
  echo "  macOS (Homebrew):" >&2
  echo "    brew install pipx && pipx ensurepath" >&2
  echo >&2
  echo "  Other platforms:" >&2
  echo "    python3 -m pip install --user pipx && pipx ensurepath" >&2
  echo >&2
}

install_cli() {
  # Inputs: repo root, python executable. Runs pipx install -e, forcing reinstall if already present.
  local repo_root="$1"
  local python_cmd="$2"
  if pipx list 2>/dev/null | grep -q "diagonal-blend"; then
    log_step "Reinstalling existing pipx package..."
    pipx install --force -e "$repo_root" --python "$python_cmd"
  else
    log_step "Installing with pipx..."
    pipx install -e "$repo_root" --python "$python_cmd"
  fi
}

verify_cli_on_path() {
  # Returns 0 if diag_blend is reachable on PATH.
  command -v diag_blend >/dev/null 2>&1
}

print_success() {
  echo >&2
  log_step "Installation complete. Try:"
  echo "  diag_blend --help" >&2
  echo "  diag_blend image1.png image2.png -o blended.png --angle 45" >&2
}

main() {
  local repo_root
  local python_cmd=""
  repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

  # Step 1: Check python3.10+ and pipx.
  log_step "Step 1/3: Checking prerequisites..."
  require_python
  python_cmd="$PYTHON_CMD"
  log_step "Using $("$python_cmd" --version)"

  if ! command -v pipx >/dev/null 2>&1; then
    print_pipx_install_help
    exit 1
  fi

  # Step 2: Install via pipx.
  log_step "Step 2/3: Installing diag_blend CLI..."
  install_cli "$repo_root" "$python_cmd"

  # Step 3: Verify PATH.
  log_step "Step 3/3: Verifying diag_blend is on PATH..."
  if verify_cli_on_path; then
    print_success
  else
    log_step "diag_blend was installed but is not on PATH yet."
    echo >&2
    echo "Run:  pipx ensurepath" >&2
    echo "Then restart your shell and try:  diag_blend --help" >&2
    exit 1
  fi
}

main "$@"

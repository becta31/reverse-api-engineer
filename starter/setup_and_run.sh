#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
case "$(uname -s):$(uname -m)" in Darwin:x86_64) echo "Intel macOS is not supported." >&2; exit 1;; esac
if ! command -v node >/dev/null || ! node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 20 ? 0 : 1)' || ! command -v npx >/dev/null; then
  echo "Node.js 20+ (with npm/npx) is required for OpenCode and agent mode." >&2
  exit 1
fi

if [[ "${1:-}" == "--from-fork" ]]; then
  shift
  command -v uv >/dev/null || { echo "Install uv first: https://docs.astral.sh/uv/" >&2; exit 1; }
  ROOT="$(dirname "$HERE")"
  if [[ ! -f "$ROOT/pyproject.toml" ]]; then
    ROOT="$HOME/reverse-api-engineer"
    if [[ ! -d "$ROOT/.git" ]]; then
      git clone https://github.com/becta31/reverse-api-engineer.git "$ROOT"
    fi
  fi
  cd "$ROOT"
  uv sync --extra manual
  uv run playwright install chromium
  RUN=(uv run reverse-api-engineer)
elif [[ "${1:-}" == --* ]]; then
  echo "Usage: bash setup_and_run.sh [--from-fork]" >&2
  exit 2
elif command -v uv >/dev/null; then
  uv tool install "reverse-api-engineer[manual]"
  uv tool run --from "reverse-api-engineer[manual]" playwright install chromium
  RUN=(uv tool run --from "reverse-api-engineer[manual]" reverse-api-engineer)
else
  VENV="$HOME/.reverse-api/starter-venv"
  "$PYTHON" -m venv "$VENV"
  "$VENV/bin/python" -m pip install "reverse-api-engineer[manual]"
  "$VENV/bin/python" -m playwright install chromium
  RUN=("$VENV/bin/reverse-api-engineer")
fi

CONFIG="$HOME/.reverse-api/config.json"
umask 077
mkdir -p "$(dirname "$CONFIG")"
if [[ -f "$CONFIG" ]] && ! cmp -s "$HERE/rae-config.json" "$CONFIG"; then
  cp -p "$CONFIG" "$CONFIG.bak.$(date +%Y%m%d-%H%M%S).$$"
fi
if [[ ! -f "$CONFIG" ]] || ! cmp -s "$HERE/rae-config.json" "$CONFIG"; then
  cp "$HERE/rae-config.json" "$CONFIG"
fi
exec "${RUN[@]}" "$@"

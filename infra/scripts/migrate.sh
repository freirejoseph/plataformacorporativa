#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/plataformacorporativa"
cd "$ROOT"
PYTHON="${ROOT}/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
  PYTHON="$(command -v python3)"
fi
"$PYTHON" -m alembic upgrade head
echo "migrated"

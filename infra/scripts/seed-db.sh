#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/plataformacorporativa"
cd "$ROOT"
PYTHON="${ROOT}/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
  PYTHON="$(command -v python3)"
fi
SEED_DEMO_DATA=true "$PYTHON" - <<'PY'
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

root = Path("/home/plataformacorporativa")
module_path = root / "apps" / "accesos-menues" / "backend" / "main.py"
spec = spec_from_file_location("accesos_menues_main", module_path)
if spec is None or spec.loader is None:
    raise RuntimeError("No se pudo cargar el backend")
module = module_from_spec(spec)
spec.loader.exec_module(module)
module.bootstrap_database()
print("seeded")
PY

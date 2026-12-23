#!/usr/bin/env bash
set -euo pipefail

PORT="${PLATAFORMA_PORT:-8011}"
curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null
echo "ok"

#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

command -v docker >/dev/null || {
  echo "docker is required" >&2
  exit 1
}
docker compose version >/dev/null

./scripts/render-config.sh "${1:-}"
docker compose pull xray
docker compose up -d
docker compose ps

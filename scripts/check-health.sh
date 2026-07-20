#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

[[ -f .env ]] || {
  echo ".env is missing; run scripts/render-config.sh first" >&2
  exit 1
}

set -a
. ./.env
set +a

container="$(docker compose ps --status running -q xray || true)"
[[ -n "$container" ]] || {
  echo "xray container is not running" >&2
  exit 1
}

docker compose exec -T xray xray run -test -config /etc/xray/config.json

if command -v ss >/dev/null; then
  for port in "$VLESS_PORT" "$SS_PORT"; do
    ss -lntH "sport = :$port" | grep -q . || {
      echo "TCP port $port is not listening" >&2
      exit 1
    }
  done
  ss -lunH "sport = :$SS_PORT" | grep -q . || {
    echo "UDP port $SS_PORT is not listening" >&2
    exit 1
  }
fi

echo "healthy"

#!/usr/bin/env bash
set -euo pipefail

echo "## OS"
if [ -f /etc/os-release ]; then
  cat /etc/os-release
fi

echo "## Kernel"
uname -a

echo "## Public IPv4"
curl -4 -fsS --max-time 10 https://api.ipify.org || true
echo

echo "## Interfaces"
ip -4 addr show || true

echo "## Listeners"
ss -lntup || true

echo "## Docker"
command -v docker || true
docker --version 2>/dev/null || true
docker compose version 2>/dev/null || true

echo "## Xray"
command -v xray || true
xray version 2>/dev/null | head -n 1 || true
systemctl is-active xray 2>/dev/null || true

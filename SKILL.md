---
name: vps-proxy-deploy
description: Deploy and operate a lightweight self-hosted VPS proxy stack using Xray, VLESS REALITY, Shadowsocks, Docker/systemd, and Mihomo/Clash client configuration. Use when setting up, migrating, monitoring, troubleshooting, or packaging a personal VPS proxy/relay node.
---

# VPS Proxy Deploy

Use this skill for personal VPS proxy deployments that need Xray with VLESS REALITY and/or Shadowsocks, Mihomo/Clash client output, Docker packaging, health checks, and operational recovery.

## Default Approach

Prefer the Docker stack in `scripts/` and `references/docker-stack.md` for new VPS deployments. Prefer native systemd only when Docker is unavailable, the server already runs a native Xray install, or the user explicitly wants to avoid containers.

Never hardcode existing production secrets in skill files. Generate fresh UUIDs, REALITY keys, short IDs, and Shadowsocks passwords per deployment unless the user explicitly provides values to preserve.

## Workflow

1. Inspect the server:
   - OS, architecture, public IP, existing listeners, firewall, Docker availability.
   - Confirm SSH stays reachable and avoid touching its port.
2. Choose deployment mode:
   - Docker Compose for new or repeatable installs.
   - Native systemd for existing Xray instances or very small systems where Docker is not desired.
3. Generate parameters:
   - VLESS UUID.
   - REALITY X25519 private/public key pair.
   - Short ID.
   - Shadowsocks password.
   - Candidate ports, with a direct reachability test from the user's local network when possible.
4. Render server config and client profiles.
5. Start services with automatic recovery:
   - Docker: `restart: unless-stopped`, host-side health checks when needed, log size limits.
   - systemd: `Restart=always`, `ExecStartPre` config test, healthcheck timer, logrotate.
6. Verify:
   - Service active.
   - Expected TCP/UDP listeners.
   - Mihomo/Clash delay API or a local proxy request.
   - Server logs show accepted connections.
7. Document outputs:
   - Mihomo YAML.
   - VLESS URL.
   - Shadowsocks URL.
   - Recovery commands.

## References

Read only the reference needed for the task:

- `references/docker-stack.md` for Docker/Compose deployment and migration.
- `references/native-systemd.md` for hardening an existing native Xray service.
- `references/clash-mihomo.md` for client configuration and group integration.
- `references/operations.md` for validation, monitoring, rollback, and common failure modes.

## Bundled Scripts

- `scripts/generate_xray_stack.py`: render `.env`, Xray config, Mihomo profile, and share links.
- `scripts/check-xray-health.sh`: host-side health check for native systemd deployments.
- `scripts/inspect-server.sh`: collect OS, IP, listeners, Docker, and Xray status.

For Docker deployments, use the included `docker-compose.yml`, `scripts/init.sh`, and `scripts/check-health.sh`.

## Feedback and evolution

Report inaccurate instructions, platform compatibility problems, or unsafe defaults through the repository. Keep reports free of server addresses, credentials, generated links, and unredacted logs. Changes to deployment defaults should include a reproducible validation step.

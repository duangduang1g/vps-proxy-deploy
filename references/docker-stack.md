# Docker Stack Reference

Use Docker Compose when the user wants repeatable deployment, migration to new VPS/IPs, or an artifact that can be copied between servers.

## Recommended Layout

```text
xray-proxy-stack/
├── docker-compose.yml
├── .env
├── .env.example
├── config/
│   └── config.json
├── scripts/
│   ├── init.sh
│   ├── render-config.sh
│   └── check-health.sh
├── output/
└── logs/
```

## Compose Pattern

Prefer `network_mode: host` for a single-purpose VPS. It avoids port mapping surprises and keeps REALITY/Shadowsocks routing simple.

Use explicit ports only if the host runs other services or the user needs stricter container isolation.

Set Docker logging:

```yaml
logging:
  driver: json-file
  options:
    max-size: "10m"
    max-file: "5"
```

Avoid relying on an image-internal Compose `healthcheck` unless the exact image tools are verified. Minimal Xray images may not include `nc`, `curl`, or shell helpers. For recovery, rely on `restart: unless-stopped` for process crashes and use the bundled host-side `scripts/check-health.sh` or a systemd timer when port-level checks are required.

## Environment Variables

Required:

- `SERVER_IP`
- `VLESS_PORT`
- `SS_PORT`
- `VLESS_UUID`
- `REALITY_PRIVATE_KEY`
- `REALITY_PUBLIC_KEY`
- `REALITY_SHORT_ID`
- `REALITY_SERVER_NAME`
- `REALITY_DEST`
- `SS_METHOD`
- `SS_PASSWORD`
- `NODE_NAME`

When migrating to a new VPS, usually only `SERVER_IP` and blocked ports need to change. Regenerate client output after changing them.

## Verification

Run:

```bash
docker compose ps
docker compose logs --tail=80 xray
ss -lntup | grep -E "VLESS_PORT|SS_PORT"
./scripts/check-health.sh
```

From a client network, test the exported Mihomo profile with the local controller API or import it into Clash Verge.

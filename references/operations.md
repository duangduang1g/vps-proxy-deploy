# Operations Reference

## Preflight

Check:

```bash
curl -4 https://api.ipify.org
ss -lntup
df -h /
free -h
```

Confirm the planned ports do not conflict with SSH or other services.

## Runtime Checks

Docker:

```bash
docker compose ps
docker compose logs --tail=80 xray
```

Systemd:

```bash
systemctl status xray --no-pager
journalctl -u xray -n 80 --no-pager
journalctl -t xray-healthcheck -n 50 --no-pager
```

Network:

```bash
ss -lntup | grep -E "<VLESS_PORT>|<SS_PORT>"
```

Client:

```bash
curl --unix-socket /tmp/verge/verge-mihomo.sock \
  -H "Authorization: Bearer <secret>" \
  "http://localhost/proxies/<node>/delay?timeout=10000&url=http%3A%2F%2Fcp.cloudflare.com%2Fgenerate_204"
```

## Rollback

Keep timestamped backups before changing:

- Xray config.
- systemd drop-ins.
- Clash/Mihomo generated config.
- Docker `.env`.

For Docker, rollback is usually replacing `.env` and `config/config.json`, then:

```bash
docker compose up -d --force-recreate
```

For systemd:

```bash
systemctl daemon-reload
systemctl restart xray
```

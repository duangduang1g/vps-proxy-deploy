# Native Systemd Reference

Use native systemd when Xray is already installed outside Docker or the user wants minimal overhead on a small VPS.

## Hardening Pattern

Create `/etc/systemd/system/xray.service.d/20-codex-hardening.conf`:

```ini
[Unit]
StartLimitIntervalSec=60
StartLimitBurst=10

[Service]
ExecStartPre=/usr/local/bin/xray run -test -config /usr/local/etc/xray/config.json
Restart=always
RestartSec=3
LimitNOFILE=1000000
TasksMax=512
MemoryMax=768M
```

Adjust `MemoryMax` for the server size. For 1GB RAM, `768M` leaves system headroom.

## Health Timer

Install a oneshot service and timer that checks:

- `systemctl is-active xray`
- VLESS TCP listener.
- Shadowsocks TCP listener.
- Shadowsocks UDP listener.

If unhealthy and config test passes, restart Xray.

## Log Rotation

For `/var/log/xray/*.log`:

```text
daily
rotate 14
missingok
notifempty
compress
delaycompress
copytruncate
create 0644 nobody nogroup
```

Use `copytruncate` because Xray writes log files directly and may not reopen descriptors on signal.

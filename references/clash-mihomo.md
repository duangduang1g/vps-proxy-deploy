# Clash/Mihomo Reference

The deployment should generate a Mihomo-compatible YAML section for:

- VLESS REALITY Vision.
- Shadowsocks.
- Optional select groups.

## VLESS REALITY Node

Required fields:

```yaml
type: vless
server: <SERVER_IP>
port: <VLESS_PORT>
uuid: <VLESS_UUID>
udp: true
tls: true
network: tcp
servername: <REALITY_SERVER_NAME>
flow: xtls-rprx-vision
client-fingerprint: chrome
reality-opts:
  public-key: <REALITY_PUBLIC_KEY>
  short-id: <REALITY_SHORT_ID>
```

## Shadowsocks Node

```yaml
type: ss
server: <SERVER_IP>
port: <SS_PORT>
cipher: chacha20-ietf-poly1305
password: <SS_PASSWORD>
udp: true
```

## TUN Loop Prevention

When the client runs Mihomo TUN, add the proxy server IP to both:

```yaml
tun:
  route-exclude-address:
    - <SERVER_IP>/32
rules:
  - IP-CIDR,<SERVER_IP>/32,DIRECT,no-resolve
```

This prevents the client from routing its connection to the proxy server back through the proxy.

## Common Timeout Cause

If the node times out but the service is running, test whether the chosen port is reachable from the user's local network. Some paths block `443`; switch to a reachable high port if needed.

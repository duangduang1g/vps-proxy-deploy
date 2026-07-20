#!/usr/bin/env python3
import argparse
import base64
import json
import os
import secrets
import shlex
import subprocess
import sys
import urllib.parse
import uuid
from pathlib import Path


def env_value(name, default=""):
    return os.environ.get(name, default)


def require(value, name):
    if not value:
        raise SystemExit(f"missing required value: {name}")
    return value


def rand_hex(n):
    return secrets.token_hex(n)


def rand_b64(n):
    return base64.urlsafe_b64encode(secrets.token_bytes(n)).decode().rstrip("=")


def try_xray_x25519():
    try:
        proc = subprocess.run(
            ["xray", "x25519"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except Exception:
        return "", ""
    private_key = ""
    public_key = ""
    for line in proc.stdout.splitlines():
        if line.startswith("PrivateKey:"):
            private_key = line.split(":", 1)[1].strip()
        if line.startswith("PublicKey:") or line.startswith("Password (PublicKey):"):
            public_key = line.split(":", 1)[1].strip()
    return private_key, public_key


def render_config(values):
    return {
        "log": {
            "loglevel": "warning",
            "access": "/var/log/xray/access.log",
            "error": "/var/log/xray/error.log",
        },
        "inbounds": [
            {
                "tag": "vless-reality-in",
                "listen": "0.0.0.0",
                "port": int(values["VLESS_PORT"]),
                "protocol": "vless",
                "settings": {
                    "clients": [
                        {
                            "id": values["VLESS_UUID"],
                            "flow": "xtls-rprx-vision",
                            "email": values["NODE_NAME"],
                        }
                    ],
                    "decryption": "none",
                },
                "streamSettings": {
                    "network": "tcp",
                    "security": "reality",
                    "realitySettings": {
                        "show": False,
                        "dest": values["REALITY_DEST"],
                        "xver": 0,
                        "serverNames": [values["REALITY_SERVER_NAME"]],
                        "privateKey": values["REALITY_PRIVATE_KEY"],
                        "shortIds": [values["REALITY_SHORT_ID"]],
                    },
                },
                "sniffing": {
                    "enabled": True,
                    "destOverride": ["http", "tls", "quic"],
                },
            },
            {
                "tag": "shadowsocks-in",
                "listen": "0.0.0.0",
                "port": int(values["SS_PORT"]),
                "protocol": "shadowsocks",
                "settings": {
                    "method": values["SS_METHOD"],
                    "password": values["SS_PASSWORD"],
                    "network": "tcp,udp",
                },
            },
        ],
        "outbounds": [
            {"tag": "direct", "protocol": "freedom"},
            {"tag": "block", "protocol": "blackhole"},
        ],
    }


def ss_uri(values):
    userinfo = f"{values['SS_METHOD']}:{values['SS_PASSWORD']}"
    encoded = base64.urlsafe_b64encode(userinfo.encode()).decode().rstrip("=")
    name = urllib.parse.quote(f"{values['NODE_NAME']}-SS")
    return f"ss://{encoded}@{values['SERVER_IP']}:{values['SS_PORT']}#{name}"


def vless_uri(values):
    name = urllib.parse.quote(f"{values['NODE_NAME']}-Reality")
    query = urllib.parse.urlencode(
        {
            "encryption": "none",
            "flow": "xtls-rprx-vision",
            "security": "reality",
            "sni": values["REALITY_SERVER_NAME"],
            "fp": "chrome",
            "pbk": values["REALITY_PUBLIC_KEY"],
            "sid": values["REALITY_SHORT_ID"],
            "type": "tcp",
            "spx": "/",
        }
    )
    return f"vless://{values['VLESS_UUID']}@{values['SERVER_IP']}:{values['VLESS_PORT']}?{query}#{name}"


def mihomo_yaml(values):
    return f"""port: 7890
socks-port: 7891
allow-lan: false
mode: rule
log-level: info

tun:
  route-exclude-address:
    - {values['SERVER_IP']}/32

proxies:
  - name: {values['NODE_NAME']}-SS
    type: ss
    server: {values['SERVER_IP']}
    port: {values['SS_PORT']}
    cipher: {values['SS_METHOD']}
    password: {values['SS_PASSWORD']}
    udp: true
  - name: {values['NODE_NAME']}-Reality
    type: vless
    server: {values['SERVER_IP']}
    port: {values['VLESS_PORT']}
    uuid: {values['VLESS_UUID']}
    udp: true
    tls: true
    network: tcp
    servername: {values['REALITY_SERVER_NAME']}
    flow: xtls-rprx-vision
    client-fingerprint: chrome
    reality-opts:
      public-key: {values['REALITY_PUBLIC_KEY']}
      short-id: {values['REALITY_SHORT_ID']}

proxy-groups:
  - name: PROXY
    type: select
    proxies:
      - {values['NODE_NAME']}-SS
      - {values['NODE_NAME']}-Reality
      - DIRECT

rules:
  - IP-CIDR,{values['SERVER_IP']}/32,DIRECT,no-resolve
  - GEOIP,LAN,DIRECT
  - MATCH,PROXY
"""


def write_env(path, values):
    lines = [f"{k}={shlex.quote(str(v))}" for k, v in values.items()]
    path.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=".")
    parser.add_argument("--server-ip", default=env_value("SERVER_IP"))
    parser.add_argument("--node-name", default=env_value("NODE_NAME", "VPS-US"))
    parser.add_argument("--vless-port", default=env_value("VLESS_PORT", "58987"))
    parser.add_argument("--ss-port", default=env_value("SS_PORT", "58988"))
    parser.add_argument("--write-env", action="store_true")
    args = parser.parse_args()

    private_key = env_value("REALITY_PRIVATE_KEY")
    public_key = env_value("REALITY_PUBLIC_KEY")
    if not private_key or not public_key:
        private_key, public_key = try_xray_x25519()
    if not private_key or not public_key:
        raise SystemExit(
            "could not generate REALITY keys; install xray or set both "
            "REALITY_PRIVATE_KEY and REALITY_PUBLIC_KEY"
        )

    values = {
        "SERVER_IP": require(args.server_ip, "SERVER_IP"),
        "NODE_NAME": args.node_name,
        "VLESS_PORT": args.vless_port,
        "SS_PORT": args.ss_port,
        "VLESS_UUID": env_value("VLESS_UUID", str(uuid.uuid4())),
        "REALITY_PRIVATE_KEY": private_key,
        "REALITY_PUBLIC_KEY": public_key,
        "REALITY_SHORT_ID": env_value("REALITY_SHORT_ID", rand_hex(8)),
        "REALITY_SERVER_NAME": env_value("REALITY_SERVER_NAME", "www.microsoft.com"),
        "REALITY_DEST": env_value("REALITY_DEST", "www.microsoft.com:443"),
        "SS_METHOD": env_value("SS_METHOD", "chacha20-ietf-poly1305"),
        "SS_PASSWORD": env_value("SS_PASSWORD", rand_b64(18)),
    }

    out = Path(args.out_dir)
    (out / "config").mkdir(parents=True, exist_ok=True)
    (out / "output").mkdir(parents=True, exist_ok=True)
    (out / "config" / "config.json").write_text(json.dumps(render_config(values), indent=2) + "\n")
    (out / "output" / "mihomo.yaml").write_text(mihomo_yaml(values))
    (out / "output" / "ss-link.txt").write_text(ss_uri(values) + "\n")
    (out / "output" / "vless-link.txt").write_text(vless_uri(values) + "\n")
    if args.write_env:
        write_env(out / ".env", values)
    print(f"rendered stack files in {out}")
    print(f"SS: {ss_uri(values)}")
    print(f"VLESS: {vless_uri(values)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
set -u

SERVICE="${XRAY_SERVICE:-xray.service}"
XRAY_BIN="${XRAY_BIN:-/usr/local/bin/xray}"
CONFIG="${XRAY_CONFIG:-/usr/local/etc/xray/config.json}"
VLESS_PORT="${VLESS_PORT:-58987}"
SS_PORT="${SS_PORT:-58988}"

restart_needed=0
reasons=()

if ! systemctl is-active --quiet "$SERVICE"; then
  restart_needed=1
  reasons+=("service_not_active")
fi

if ! ss -lntH "sport = :$VLESS_PORT" | grep -q .; then
  restart_needed=1
  reasons+=("vless_tcp_${VLESS_PORT}_not_listening")
fi

if ! ss -lntH "sport = :$SS_PORT" | grep -q .; then
  restart_needed=1
  reasons+=("ss_tcp_${SS_PORT}_not_listening")
fi

if ! ss -lunH "sport = :$SS_PORT" | grep -q .; then
  restart_needed=1
  reasons+=("ss_udp_${SS_PORT}_not_listening")
fi

if (( restart_needed == 0 )); then
  logger -t xray-healthcheck "healthy"
  exit 0
fi

if [ -x "$XRAY_BIN" ] && [ -f "$CONFIG" ]; then
  if ! "$XRAY_BIN" run -test -config "$CONFIG" >/tmp/xray-healthcheck-config-test.log 2>&1; then
    logger -t xray-healthcheck "unhealthy: ${reasons[*]}; config_test_failed; not restarting"
    cat /tmp/xray-healthcheck-config-test.log >&2
    exit 1
  fi
fi

logger -t xray-healthcheck "unhealthy: ${reasons[*]}; restarting $SERVICE"
systemctl restart "$SERVICE"
sleep 2

if systemctl is-active --quiet "$SERVICE" \
  && ss -lntH "sport = :$VLESS_PORT" | grep -q . \
  && ss -lntH "sport = :$SS_PORT" | grep -q . \
  && ss -lunH "sport = :$SS_PORT" | grep -q .; then
  logger -t xray-healthcheck "recovered"
  exit 0
fi

logger -t xray-healthcheck "restart_attempt_failed"
exit 1

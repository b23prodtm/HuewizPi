#!/usr/bin/env bash
# shellcheck shell=bash
# Resolve secrets without baking them into images or compose files.
# Lookup order for NAME:
#   1. environment variable NAME. On balenaCloud this is the only route
#      the platform provides: a dashboard variable (fleet or device,
#      all services or scoped to this service) is injected into the
#      container environment and overrides compose/Dockerfile defaults.
#      balena compose does no ${VAR:-default} substitution and supports
#      neither env_file nor secrets:, and balena does not mount
#      /run/secrets.
#   2. file referenced by NAME_FILE (local Docker Compose / *_FILE
#      convention; on balena it only works if that file already exists
#      inside the container or on a volume by some other means)
#   3. ${SECRETS_DIR}/NAME (default /run/secrets; only populated where
#      the runtime mounts it, e.g. local Docker secrets -- never by
#      balenaCloud)
#   4. ${SECRETS_STORE}/NAME (persisted on the hapwizard volume)
#   5. generated random value (only when a 2nd argument "generate" is given),
#      persisted to ${SECRETS_STORE} with mode 600.
SECRETS_DIR="${SECRETS_DIR:-/run/secrets}"
SECRETS_STORE="${SECRETS_STORE:-/etc/hapwizard/secrets}"

function secret_get() {
  local name="$1" mode="${2:-}" file value
  value="${!name:-}"
  if [ -z "$value" ]; then
    file="${name}_FILE"; file="${!file:-}"
    [ -n "$file" ] && [ -r "$file" ] && value="$(cat "$file")"
  fi
  [ -z "$value" ] && [ -r "${SECRETS_DIR}/${name}" ] && value="$(cat "${SECRETS_DIR}/${name}")"
  [ -z "$value" ] && [ -r "${SECRETS_STORE}/${name}" ] && value="$(cat "${SECRETS_STORE}/${name}")"
  if [ -z "$value" ] && [ "$mode" = "generate" ]; then
    value="$(head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 20)"
    ( umask 077; mkdir -p "${SECRETS_STORE}" && printf '%s' "$value" > "${SECRETS_STORE}/${name}" )
  fi
  printf '%s' "$value"
}

# export_secrets: resolve the secrets used by this project into the environment.
function export_secrets() {
  local legacy_ap_password="${PRIV_PASSWD:-}"
  local legacy_wifi_password="${WAN_PASSWD:-}"
  PRIV_PASSWD="$(secret_get AP_PASSWORD)"
  PRIV_PASSWD="${PRIV_PASSWD:-${legacy_ap_password}}"
  if [ -z "${PRIV_PASSWD}" ]; then
    PRIV_PASSWD="$(secret_get AP_PASSWORD generate)"
  fi
  [ -n "${PRIV_PASSWD}" ] && export PRIV_PASSWD
  WAN_PASSWD="$(secret_get WIFI_PASSWORD)"
  WAN_PASSWD="${WAN_PASSWD:-${legacy_wifi_password}}"
  export WAN_PASSWD
  PRIV_SSID="${AP_SSID:-${PRIV_SSID:-HuewizPi}}"
  WAN_SSID="${WIFI_SSID:-${WAN_SSID:-}}"
  export PRIV_SSID WAN_SSID
}

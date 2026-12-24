#!/bin/sh
# HuewizPi experimental PiZiGate service gate (see zigbee2mqtt/entrypoint.sh).
# Mosquitto only runs when HUEWIZPI_COORDINATOR=zigate; otherwise it idles
# so existing deCONZ-only deployments are unchanged.
set -eu

if [ "${HUEWIZPI_COORDINATOR:-deconz}" != "zigate" ]; then
  echo "huewizpi: HUEWIZPI_COORDINATOR=${HUEWIZPI_COORDINATOR:-deconz} (not zigate), Mosquitto idle"
  exec sleep infinity
fi

exec mosquitto -c /mosquitto/config/huewizpi.conf

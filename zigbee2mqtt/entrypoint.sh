#!/bin/sh
# HuewizPi experimental PiZiGate service gate.
# balenaCloud does not support compose profiles, so activation is by the
# HUEWIZPI_COORDINATOR fleet/device variable: only "zigate" starts
# Zigbee2MQTT; anything else (default "deconz") idles without touching
# /dev/ttyAMA0, so deCONZ keeps sole ownership of the UART.
set -eu

if [ "${HUEWIZPI_COORDINATOR:-deconz}" != "zigate" ]; then
  echo "huewizpi: HUEWIZPI_COORDINATOR=${HUEWIZPI_COORDINATOR:-deconz} (not zigate), Zigbee2MQTT idle"
  exec sleep infinity
fi

# PiZiGate production-mode sequence: FLASH (GPIO27) high, pulse RESET
# (GPIO17) low then high. Best effort via sysfs GPIO from this privileged
# container; on balenaOS /sys/class/gpio may be absent on newer kernels,
# in which case we warn and let Zigbee2MQTT try the UART anyway.
gpio_write() {
  pin="$1"
  value="$2"
  if [ ! -d "/sys/class/gpio/gpio${pin}" ]; then
    echo "$pin" > /sys/class/gpio/export 2>/dev/null || return 1
  fi
  echo out > "/sys/class/gpio/gpio${pin}/direction" 2>/dev/null || return 1
  echo "$value" > "/sys/class/gpio/gpio${pin}/value" 2>/dev/null || return 1
}

if gpio_write 27 1 && gpio_write 17 0; then
  sleep 1
  if gpio_write 17 1; then
    echo "huewizpi: PiZiGate production-mode GPIO sequence applied (GPIO27=1, GPIO17 pulsed)"
  else
    echo "huewizpi: WARNING could not release PiZiGate RESET (GPIO17)"
  fi
else
  echo "huewizpi: WARNING GPIO sysfs unavailable, PiZiGate production-mode sequence NOT applied"
fi

exec docker-entrypoint.sh /sbin/tini -- node index.js

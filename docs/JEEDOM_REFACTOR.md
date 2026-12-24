# HuewizPi — Jeedom refactoring plan (Raspberry Pi 64-bit / aarch64)

Status: **proposal for review, do not merge/deploy without explicit decision.**
Requested by Tina on 2026-12-24: evaluate a Jeedom conversion once a 64-bit
Raspberry Pi is available, PiZiGate (JN5189) as the Zigbee coordinator,
RaspBee left aside (not owned), Philips WiZ via third-party plugins,
Google Home voice commands and HomeKit/iPhone access. This plan is parallel
to the experimental Zigbee2MQTT PiZiGate service (PR #63); it does not
replace it and must not be merged over it without reconciliation.

## Verified findings (2026-12-24)

### Jeedom Docker on aarch64
- Official image `jeedom/jeedom:latest` (Debian bookworm) with a documented
  one-service compose: volumes `http:/var/www/html`, `db:/var/lib/mysql`,
  tmpfs `/tmp/jeedom`, port mapping to container 80, healthcheck.
  Jeedom states Docker instances are **not covered by official support**.
- Community images exist for arm64: `edgd1er/jeedom-rpi` (amd64/arm64/armv7,
  actively versioned) and `nricheton/jeedom-optimized` (amd64/arm64, based on
  the official image, Homebridge dependencies preinstalled).
- Consequence for HuewizPi: Jeedom targets an **aarch64 fleet** (Pi 3/4/5
  64-bit), not the current armv7hf Pi 2. Root `docker-compose.yml` stays
  untouched in this PR so the current fleet and PR #63 keep working; the
  proposed stack lives in `docker-compose.jeedom.yml` until Tina decides.
- Persistence on balenaOS: named volumes `jeedom_http` and `jeedom_db`
  survive releases; Jeedom's own backup/restore remains the migration path.
- Port 80: Jeedom Apache serves its homepage on container port 80, mapped
  `80:80` in the proposal, which would satisfy the balena public-URL
  completeness criterion (homepage on port 80) once a device runs it.

### PiZiGate plugin
- **Abeille (ZigBee-ZiGate)** by kiwihc16: free on the Jeedom Market,
  PiZiGate-proven, creates the Zigbee "ruche" on detection, drives the
  PiZiGate production-mode GPIO sequence itself. This is the PiZiGate plugin
  to use. JN5189 note: PiZiGate+ is sold as Jeedom-compatible; real pairing
  on Tina's board still has to be proven on hardware.
- **ZiGate** by doudz: free, less complete than Abeille.
- **JeeZigbee** by Jeedom SAS: 6.00 EUR, based on Zigbee2MQTT; a Market
  review reports PiZiGate not working with it — not the PiZiGate route.
- GPIO: GPIO17 (pin 11) RESET, GPIO27 (pin 13) FLASH, UART `/dev/ttyAMA0`.
  On a 64-bit Pi 3/4/5, Bluetooth occupies the PL011 UART: set fleet variable
  `BALENA_HOST_CONFIG_dtoverlay="disable-bt"` (append to existing overlays)
  and `BALENA_HOST_CONFIG_enable_uart=1`, as in the README FAQ.

### Philips WiZ
- **wifilightV2**: 6.00 EUR TTC, controls Philips WiZ (and Tapo, Kasa,
  Govee, Tuya, Yeelight, Nanoleaf, ...) locally without internet. This is
  the WiZ route inside Jeedom.

### Google Home voice commands
- **Google Smart Home** plugin: 4 EUR, cloud mode requires the Jeedom voice
  services subscription (12 EUR/year, 3 months included with the plugin)
  and Jeedom reachable over HTTPS with a valid certificate (Jeedom DNS
  service pack or own domain). Standalone mode exists but Google test sync
  lapses every 3 days — not viable day to day. Budget: 4 EUR + 12 EUR/year.

### HomeKit / iPhone
- **Homebridge plugin for Jeedom**: 6.00 EUR, exposes Jeedom equipments to
  Siri/Home/Eve. Market warning, still current: **not supported on Docker,
  Raspberry Pi 1-2, Zero, 32-bit**. A 64-bit Pi removes the Pi 1-2/32-bit
  blocker, but **Docker remains explicitly unsupported** — and balenaOS is
  Docker. Running it here would be unsupported, however well documented.
- Therefore Jeedom does **not** cleanly replace the standalone Homebridge
  service for HomeKit under balenaOS. Options: keep HuewizPi's Homebridge
  service next to Jeedom (HomeKit bridge, plugins ecosystem), or accept the
  unsupported Jeedom Homebridge plugin, or use Jeedom's mobile app without
  native HomeKit.

## Should Homebridge be uninstalled to save space?
- What Jeedom replaces: home-automation brain (scenarios, history), ZiGate
  via Abeille, WiZ via wifilightV2, Google Home via paid cloud relay.
- What it does not replace under balenaOS/Docker: the supported HomeKit
  bridge. Removing Homebridge saves one Node container (image + volume)
  but loses native iPhone/Home/Siri access unless the unsupported plugin
  is used. On a 64-bit Pi 4/5 with several GB RAM, space/RAM is not the
  binding constraint; Jeedom + MariaDB is the heavy part.
- Recommendation: **keep Homebridge** in the Jeedom stack; revisit only if
  the Jeedom Homebridge plugin gains Docker support or Tina drops HomeKit.

## Proposed stack (`docker-compose.jeedom.yml`, aarch64 only)
- `jeedom`: `jeedom/jeedom:latest`, privileged (serial/GPIO access),
  `80:80`, volumes `jeedom_http`/`jeedom_db`, tmpfs `/tmp/jeedom`,
  device `/dev/ttyAMA0`, healthcheck on port 80.
- No `deconz` service (RaspBee left aside, Tina does not own one), no
  Passbolt/db change proposed here — deciding Passbolt's fate is separate.
- Homebridge kept as its own service in the final stack (see above); it is
  not duplicated in this proposal file to avoid two definitions drifting.

## Decision needed from Tina
1. Adopt Jeedom on the future 64-bit Pi (Abeille free + wifilightV2 6 EUR +
   Google Smart Home 4 EUR + 12 EUR/year), keeping Homebridge for HomeKit?
2. Or stay with the experimental Zigbee2MQTT route (PR #63)?
3. If Jeedom: official image vs community arm64 image, and Passbolt fate.

Nothing in this PR changes the running stack. Merge only after Tina's
explicit go-ahead and reconciliation with PR #63.



# HuewizPi — Your Containerized Universal Smart Home Hub on Raspberry Pi

**HuewizPi** turns a Raspberry Pi into an all-in-one, containerized **smart home gateway** and **IoT access point** powered by **balenaOS**. It unifies your smart lighting (**Philips Hue / Zigbee**), audio/media gear, and connected devices (**IoT**) into a single local hub, making them effortlessly controllable from the **Apple Home** app through seamless **Homebridge** orchestration.

[![CI](https://github.com/b23prodtm/HuewizPi/actions/workflows/ci.yml/badge.svg)](https://github.com/b23prodtm/HuewizPi/actions/workflows/ci.yml)
[![balena deploy button](https://www.balena.io/deploy.svg)](https://dashboard.balena-cloud.com/deploy?repoUrl=https://github.com/b23prodtm/HuewizPi)
---

## What is HuewizPi? (Beginner-Friendly)

When adding smart bulbs, plugs, sensors, or speakers from different brands, you quickly end up juggling multiple mobile apps and proprietary bridges.

**HuewizPi acts as your home's central conductor and universal translator—deployed in one click:**
* **Zero-Config Container Stack:** Powered by **balena**, every service runs inside isolated Docker containers. No Linux command-line headaches or broken dependencies—just flash your SD card and power on.
* **Works with Apple HomeKit:** Even if an accessory isn't officially certified for Apple Home, HuewizPi uses **Homebridge** to expose it to your iPhone, iPad, Mac, and **Siri** voice control.
* **Dedicated IoT Gateway:** Manages local network routing and acts as a clean access point for your smart home traffic.

---

## Key Features

* **One-Click Deployment with balena:** Automated over-the-air (OTA) updates, fleet management, and self-healing containers via balenaCloud.
* **Zigbee & Philips Hue Lighting Control:** Manage bulbs, switches, dimmers, and custom lighting scenes.
* **Universal Bridge via Homebridge:** Support for thousands of smart home accessories (outlets, blinds, sensors, multiroom audio/media devices) and the entire Homebridge plugin ecosystem.
* **Apple HomeKit Integration:** Quick pairing with the Apple Home app via QR code.
* **Containerized Network & Access Point:** Pre-configured container networking to isolate and route your IoT devices cleanly.

---

## Hardware Requirements

* **Raspberry Pi** (Pi 3B+, Pi 4, or Pi 5 recommended) with a microSD card (16 GB+ Class 10 / A1) and official power supply.
* **Network Connection:** Ethernet cable (recommended for stability) or Wi-Fi.
* *(Optional)* A USB Zigbee coordinator dongle (e.g., ConBee II, Sonoff Zigbee 3.0) or an existing Philips Hue Bridge, depending on your setup.

---

## Quick Start (One-Click Deploy)

1. Click the **"Deploy with balena"** button at the very top of this page.
2. Create or select a **balenaCloud** fleet for your Raspberry Pi model.
3. **Before the device's first boot**, set the required secret variables in the balenaCloud dashboard (see [balenaCloud variables and secrets](#balenacloud-variables-and-secrets-set-before-first-boot) below). They ship empty on purpose; the Passbolt/MariaDB stack needs real values, and MariaDB only applies them when it first initialises its data volume.
4. Download the pre-configured **balenaOS** image and flash it onto your microSD card (using [balenaEtcher](https://etcher.balena.io/)).
5. Insert the SD card into your Raspberry Pi and power it on—HuewizPi will automatically download and start all containers.

For detailed configuration, environment variables, and local CLI deployment, see **[INSTALL.md](INSTALL.md)**.

### First start and hotspot portal (choosing an application)

1. Power the Raspberry Pi on and wait for the containers to start.
2. Join the HuewizPi Wi-Fi hotspot from your phone or computer
   (`HOTSPOT_MODE=portal`, the default, is the temporary configuration
   hotspot; `HOTSPOT_MODE=permanent` is the always-on access point).
3. Hotspot clients first see the **HuewizPi choice page** on the gateway
   homepage — `http://192.168.42.1/` in portal mode, `http://10.3.0.1/`
   in permanent mode. The operating system captive-portal sheet opens it
   automatically. Choose **Homebridge** (port 8581), **Passbolt**
   (HTTPS port 8443), **deCONZ / Phoscon** (8082), **Zigbee2MQTT**
   (8080), or **Wi-Fi configuration** (8081).
4. To change application later, come back to the gateway homepage above
   and pick another one; you do not need to know the ports.
5. On your home LAN, and through the balena public device URL, port 80
   keeps serving the Homebridge UI directly, as before. First Homebridge
   setup happens there (or via the choice page link): create the
   Homebridge account with a non-default password, then pair Apple Home.

| Port | Service |
| --- | --- |
| 80 | Hotspot choice page (hotspot clients) / Homebridge UI (LAN, balena public URL) |
| 8080 | Zigbee2MQTT frontend (`zigate` mode) |
| 8081 | Wi-Fi configuration portal |
| 8082 | deCONZ / Phoscon |
| 8088 / 8443 | Passbolt HTTP / HTTPS |
| 8581 | Homebridge UI (direct) |

---

## balenaCloud variables and secrets (set before first boot)

On balenaCloud, configuration and secrets reach a service **only as environment variables defined in the dashboard** (fleet or device, for all services or scoped to one service). The balena compose subset does **no** `${VAR:-default}` substitution and supports neither `env_file` nor `secrets:`; balena does not mount `/run/secrets`. The root `docker-compose.yml` therefore carries literal non-secret defaults and **empty** secret values, and dashboard variables override those compose/Dockerfile defaults at runtime.

When the same variable name exists in several scopes, precedence is (highest first):

1. **Device + service**
2. **Device (all services)**
3. **Fleet + service**
4. **Fleet (all services)**

Prefer **device + service** scope for secrets, so a password is only present in the container that needs it. The one exception below is `HUEWIZPI_COORDINATOR`: set it for **all services** (fleet or device), never on a single service, so the coordinator gate stays consistent across `deconz`, `mosquitto` and `zigbee2mqtt`.

### Required secrets — set before first boot

| Variable | Scope (service) | Notes |
| --- | --- | --- |
| `MYSQL_ROOT_PASSWORD` | `db` | Required. Unique MariaDB root password. |
| `MYSQL_PASSWORD` | `db` | Required. Password of the Passbolt database user. |
| `DATASOURCES_DEFAULT_PASSWORD` | `passbolt` | Required. **Same value** as `MYSQL_PASSWORD`. |

MariaDB applies these passwords only when it first initialises an empty `database_volume`. Changing them in the dashboard afterwards does **not** change the password inside an already-initialised volume: rotate it inside MariaDB as well, or reset the volume (which deletes the Passbolt database). That is why they must be set **before first boot**.

> **Known-placeholder warning:** releases up to v1.2.0 shipped the public placeholder value `set-in-balena-cloud` for these three variables in the compose file and in `balena.yml`. Treat that value as public and compromised: if a fleet/device variable still holds it, or a database volume was initialised with it, replace/rotate it as above before exposing the device. Never commit a real secret to this repository; the empty values in the compose file are intentional.

### Wi-Fi access point / upstream Wi-Fi (`wifi-spot` service)

| Variable | Required | Notes |
| --- | --- | --- |
| `AP_PASSWORD` | No | Access-point passphrase. If unset, a random one is generated on first start and persisted in the `hapwizard` volume store; set it explicitly before first boot if you want a known passphrase. |
| `AP_SSID` | No | Access-point name. Default `HuewizPi`. |
| `WIFI_SSID` | Only for upstream Wi-Fi | Name of the existing Wi-Fi network to join. Leave unset on Ethernet. |
| `WIFI_PASSWORD` | With `WIFI_SSID` | Passphrase of that upstream network. |
| `HOTSPOT_MODE` | No | `portal` (default) or `permanent`. |

### Optional non-secret variables

| Variable | Scope (service) | Default in compose | Notes |
| --- | --- | --- | --- |
| `HUEWIZPI_COORDINATOR` | **All services** | `deconz` | `deconz` or `zigate` (experimental PiZiGate, see FAQ). |
| `TZ` | `deconz`, `zigbee2mqtt` | `Europe/Berlin` | Time zone. |
| `DECONZ_DEVICE` | `deconz` | `/dev/ttyAMA0` | Coordinator serial device. |
| `DBUS_SYSTEM_BUS_ADDRESS` | `wifi-spot` | `unix:path=/host/run/dbus/system_bus_socket` | Normally leave unset. |
| `APP_FULL_BASE_URL` | `passbolt` | `https://passbolt.local` | Public URL of the Passbolt instance. |
| `MYSQL_DATABASE` / `MYSQL_USER` | `db` | `passbolt` / `passbolt` | If changed, keep the two rows below in sync. |
| `DATASOURCES_DEFAULT_HOST` / `DATASOURCES_DEFAULT_USERNAME` / `DATASOURCES_DEFAULT_DATABASE` | `passbolt` | `db` / `passbolt` / `passbolt` | Username/database must match `MYSQL_USER` / `MYSQL_DATABASE`. |

Host configuration is separate: `BALENA_HOST_CONFIG_*` fleet/device **configuration** variables (not service variables) are documented in the RaspBee II / PiZiGate FAQ below.

Local Docker Compose is a different route: `docker-compose.armhf` / `.aarch64` / `.x86_64` with a local `.env` (from `.env.example`) do perform `${VAR:-default}` substitution on your own machine. That mechanism does not exist on balenaCloud and must not be relied on there.

---

## FAQ

### How do I connect a deCONZ RaspBee II module on the GPIO header?

The RaspBee II is a shield: there is no wire-by-wire cabling, it plugs straight onto the GPIO header.

**Physical connection**

1. Power the Raspberry Pi off and unplug it.
2. Push the module onto the first 12 GPIO pins with no offset, starting at pin 1 (the corner pin, marked by the square pad on the board), with the antenna pointing outwards, away from the board.
3. Pin assignment (physical Raspberry Pi header pins — not the module connector numbering used in the RaspBee manual, which lists Vin, GND, RXD/TXD, SW1 and RESET):

   | Physical pin | Signal |
   | --- | --- |
   | **2** | 5 V power (Vin) |
   | **6** | GND |
   | **8** | TXD (GPIO14) |
   | **10** | RXD (GPIO15) |
   | **11** | GPIO17 (reset / SW) |
   | **12** | GPIO18 (reset / SW) |

   Note the supply is **5 V on pin 2**, not 3.3 V on pin 1. The shield connector covers these pins, so nothing else needs wiring.

**Configuration on balenaOS (HuewizPi default)**

On Raspberry Pi 3/4, Bluetooth occupies the main (PL011) UART that the RaspBee needs; disabling Bluetooth frees it as `/dev/ttyAMA0`, which is the device the `deconz` service already maps (`devices: /dev/ttyAMA0`, `DECONZ_DEVICE` defaulting to `/dev/ttyAMA0`).

Under balenaOS you do not edit `config.txt` by hand: set these fleet (or device) configuration variables in balenaCloud instead — each `BALENA_HOST_CONFIG_*` variable maps to a `config.txt` entry and the device reboots automatically when they change:

| Variable | Value | Effect |
| --- | --- | --- |
| `BALENA_HOST_CONFIG_enable_uart` | `1` | Enables the UART (`enable_uart=1`) |
| `BALENA_HOST_CONFIG_dtoverlay` | `"disable-bt"` | Disables Bluetooth, freeing the PL011 UART on GPIO 8/10 as `/dev/ttyAMA0` (`dtoverlay=disable-bt`) |

> If `BALENA_HOST_CONFIG_dtoverlay` already holds other overlays, append `"disable-bt"` to the comma-separated list of quoted entries instead of replacing it.

To keep Bluetooth instead, use `BALENA_HOST_CONFIG_dtoverlay` = `"miniuart-bt"` together with `BALENA_HOST_CONFIG_force_turbo` = `1`: Bluetooth moves to the mini UART and the PL011 stays available for the RaspBee.

**Configuration on Raspberry Pi OS (non-balena install)**

Add to `/boot/firmware/config.txt` (or `/boot/config.txt` on older releases):

```ini
enable_uart=1
dtoverlay=disable-bt
```

Then run `sudo raspi-config` → Interface Options → Serial: login shell over serial **No**, serial port hardware enabled **Yes**, and reboot. To keep Bluetooth, replace `disable-bt` with `miniuart-bt` and add `force_turbo=1`.

**Check**

After reboot, the module is available as `/dev/ttyAMA0` — the device to give deCONZ (already the HuewizPi default) or ZHA.


### What about a PiZiGate (ZiGate GPIO shield)?

**This is not a RaspBee II.** The PiZiGate is a ZiGate shield carrying a JN5189-class module already mounted on a board that plugs onto the GPIO header, starting at pin 1 (top-left pin of the header on a Raspberry Pi 2). Two different cases, two different supplies — do not mix them up:

| Case | Form | Supply |
| --- | --- | --- |
| deCONZ RaspBee II | shield | **5 V** (physical pin 2) |
| PiZiGate | shield | **3.3 V**, drawn from the Raspberry Pi |

**Physical connection**

1. Power the Raspberry Pi off and unplug it.
2. Push the PiZiGate onto the GPIO header starting at pin 1, with the **antenna pointing inwards**, over the Raspberry Pi board (the opposite orientation to the RaspBee II above).
3. Never fit it with an offset: a connector shifted by one pin can feed the wrong voltage into the module or the Pi and damage either board.
4. Control lines: **GPIO17 (physical pin 11) = RESET**, **GPIO27 (physical pin 13) = FLASH**. The UART is on pins 8/10 as usual and the module appears as `/dev/ttyAMA0`.

**Configuration**

The PiZiGate is powered at 3.3 V by the Raspberry Pi and works on Raspberry Pi 1, 2 and Zero with no Bluetooth change (those models have no Bluetooth occupying the UART — on a Raspberry Pi 2, just disable the serial login console and keep the serial port hardware enabled). On Raspberry Pi 3 / Zero W (and later Bluetooth models), disable Bluetooth first so the PL011 UART is freed as `/dev/ttyAMA0` — same `BALENA_HOST_CONFIG_dtoverlay="disable-bt"` fleet variable as for the RaspBee II under balenaOS, or `dtoverlay=disable-bt` in `config.txt` on Raspberry Pi OS.

At every boot, put the module in production (run) mode by driving FLASH high and pulsing RESET. With the wiringPi `gpio` command (wiringPi pin 0 = GPIO17, pin 2 = GPIO27), for example from `/etc/rc.local` on Raspberry Pi OS:

```sh
gpio mode 0 out
gpio mode 2 out
gpio write 2 1
gpio write 0 0
gpio write 0 1
```

(Flash mode is the same sequence with `gpio write 2 0`.) Under balenaOS there is no `rc.local`: run the equivalent GPIO sequence from a privileged container or service at startup, using BCM numbering GPIO17/GPIO27.

**Compatibility warning**

The PiZiGate speaks the **ZiGate protocol, not deCONZ**. HuewizPi's `deconz` service expects a deCONZ-compatible coordinator (RaspBee II, ConBee II, …) on `/dev/ttyAMA0`; a PiZiGate will **not** work with deCONZ as-is. It needs ZiGate-speaking software driving `/dev/ttyAMA0` instead. HuewizPi ships an **experimental, opt-in** ZiGate service for this case: Zigbee2MQTT plus a Mosquitto MQTT broker (next section). Do not run the `deconz` service on the same `/dev/ttyAMA0` as a ZiGate service — the coordinator gate below prevents that.

### Experimental: PiZiGate via Zigbee2MQTT + Mosquitto

> **Experimental.** Zigbee2MQTT's `zigate` adapter is **unmaintained upstream** and documented for JN5168/JN5169 ZiGate firmware (3.1d+). Compatibility with the JN5189-based PiZiGate is **not established** and must be proven on real hardware; there is no coordinator backup and changing the Zigbee channel means re-pairing devices. Treat this as a test path, not a supported coordinator. The supported path remains RaspBee II/ConBee with `deconz` + Homebridge.

balenaCloud does not support Compose profiles, so activation is a fleet/device variable, **`HUEWIZPI_COORDINATOR`**:

| Value | Effect |
| --- | --- |
| `deconz` (default, or unset) | `deconz` owns `/dev/ttyAMA0`; `mosquitto` and `zigbee2mqtt` idle. Existing deployments are unchanged. |
| `zigate` | `deconz` idles; `mosquitto` (MQTT on port **1883**, local network only, anonymous — do not expose it to the Internet) and `zigbee2mqtt` start. |

Set it in balenaCloud under fleet/device **Variables** (all services), then restart the device services. Rollback is the same variable back to `deconz` (or deleting it): deCONZ data is kept in its volume either way.

In `zigate` mode the `zigbee2mqtt` service:

- drives `/dev/ttyAMA0` with `adapter: zigate` (configuration is passed by `ZIGBEE2MQTT_CONFIG_*` environment variables in the compose file; persistent data in the `zigbee2mqtt_data` volume);
- publishes to the internal `mosquitto` broker (`mqtt://mosquitto:1883`, base topic `zigbee2mqtt`);
- serves its frontend on host port **8080**; host port **80** is the `homepage` service reverse-proxying the Homebridge UI in both coordinator modes, so the balena public device URL returns the Homebridge homepage (deCONZ web UI moves to host port **8082**, Passbolt stays on **8088/8443**);
- Homebridge image is pinned to `homebridge/homebridge:2026-12-22`, the last stable tag including `linux/arm/v7`; upstream `latest` dropped 32-bit ARM after that date (issue #73), so do not float it on armhf fleets;
- runs the PiZiGate production-mode GPIO sequence (GPIO27 FLASH high, GPIO17 RESET pulsed) at startup from its privileged container via sysfs GPIO, best effort: if sysfs GPIO is unavailable on the balenaOS kernel, it logs a warning and starts Zigbee2MQTT anyway — check the service log for `production-mode GPIO sequence applied`.

**HomeKit / iPhone chain:** PiZiGate → Zigbee2MQTT → MQTT (`mosquitto`, topic `zigbee2mqtt/#`) → Homebridge. There is no maintained direct Homebridge ZiGate plugin; install an MQTT plugin in the existing `homebridge` service (host network, so it reaches the broker at the device IP, port 1883) and map the `zigbee2mqtt/<device>` topics to accessories. This mapping is manual and per-device; nothing is auto-discovered into HomeKit.

**Still to prove on a real Raspberry Pi 2 + PiZiGate:** the `zigate` adapter talking to the JN5189 module at all, pairing and controlling a device, the GPIO sequence under balenaOS, and the Homebridge MQTT mapping end to end in the Apple Home app.

---

## CI (GitHub Actions)

GitHub Actions validates the Compose configurations, builds the default and architecture-specific ARM stacks under QEMU, and pulls their prebuilt images for the target platform. It also builds and starts the x86_64 stack for CI-safe services, checks service health and availability, collects logs on failure, and cleans up containers and volumes.

---

## GitHub Topics & Keywords

Recommended repository topics to improve discoverability:
`raspberry-pi` `balena` `balena-cloud` `docker-compose` `homebridge` `homekit` `smart-home` `home-automation` `philips-hue` `zigbee` `iot-gateway` `iot-hub` `apple-home`

---

## Disclaimer & Trademarks

HuewizPi is an independent open-source project and is not affiliated with, endorsed, or sponsored by Apple Inc., Signify, or balena Ltd.  
*Apple*, *HomeKit*, *iPhone*, *iPad*, *Mac*, and *Siri* are registered trademarks of Apple Inc. *Philips Hue* is a registered trademark of Signify Holding. *Zigbee* is a registered trademark of the Connectivity Standards Alliance. *balena* and *balenaOS* are trademarks of balena Ltd.

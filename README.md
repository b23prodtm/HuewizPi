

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
3. Download the pre-configured **balenaOS** image and flash it onto your microSD card (using [balenaEtcher](https://etcher.balena.io/)).
4. Insert the SD card into your Raspberry Pi and power it on—HuewizPi will automatically download and start all containers.

For detailed configuration, environment variables, and local CLI deployment, see **[INSTALL.md](INSTALL.md)**.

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


### What about an Ebyte E180-Z8910SP module (e.g. on a Raspberry Pi 2)?

**This is not a RaspBee II.** The E180-Z8910SP is a bare Ebyte module (NXP JN5189, Zigbee 3.0) running Ebyte AT-command / transparent-transmission firmware, wired pin by pin — it is not a Dresden Elektronik shield and does not speak the deCONZ/RaspBee serial protocol. HuewizPi's `deconz` service expects a deCONZ-compatible coordinator (RaspBee II, ConBee II, …) on `/dev/ttyAMA0`; an E180-Z8910SP will **not** work with deCONZ as-is. It can only be driven by software that speaks its AT command set over the UART.

Electrical warning: the module supply is **3.3 V typical, 3.6 V maximum — never 5 V** (unlike the RaspBee II shield above).

Wiring (module pin → physical Raspberry Pi header pin), for a 16-pin adapter version:

| E180-Z8910SP | Raspberry Pi |
| --- | --- |
| VCC (pin 13) | pin **1** (3.3 V) |
| GND (pins 2/14) | pin **6** (GND) |
| TX — PIO8 (pin 5) | pin **10** (RXD / GPIO15) |
| RX — PIO9 (pin 6) | pin **8** (TXD / GPIO14) |

Other datasheet pins: MODE (pin 9), BAUD_R (pin 10), PIO5 (pin 17, low = download mode, high = run), RESET (pin 37 on the bare module).

On a Raspberry Pi 2 there is no Bluetooth, so no `dtoverlay=disable-bt` is needed: just disable the serial login console (keep the serial port hardware enabled), and the module appears as `/dev/ttyAMA0`, 115200 baud by default.


### What about a PiZiGate (ZiGate GPIO shield)?

**This is neither a RaspBee II nor a bare E180-Z8910SP.** The PiZiGate is a ZiGate shield carrying a JN5189-class module (such as the Ebyte E180-Z8910SP) already mounted on a board that plugs onto the GPIO header. Three different cases, three different supplies — do not mix them up:

| Case | Form | Supply |
| --- | --- | --- |
| deCONZ RaspBee II | shield | **5 V** (physical pin 2) |
| Bare Ebyte E180-Z8910SP | module, wired pin by pin | **3.3 V** (3.6 V max, never 5 V) |
| PiZiGate | shield | **3.3 V**, drawn from the Raspberry Pi |

**Physical connection**

1. Power the Raspberry Pi off and unplug it.
2. Push the PiZiGate onto the GPIO header starting at pin 1, with the **antenna pointing inwards**, over the Raspberry Pi board (the opposite orientation to the RaspBee II above).
3. Never fit it with an offset: a connector shifted by one pin can feed the wrong voltage into the module or the Pi and damage either board.
4. Control lines: **GPIO17 (physical pin 11) = RESET**, **GPIO27 (physical pin 13) = FLASH**. The UART is on pins 8/10 as usual and the module appears as `/dev/ttyAMA0`.

**Configuration**

The PiZiGate is powered at 3.3 V by the Raspberry Pi and works on Raspberry Pi 1, 2 and Zero with no Bluetooth change (those models have no Bluetooth occupying the UART — on a Raspberry Pi 2, just disable the serial login console and keep the serial port hardware enabled, as in the E180-Z8910SP case above). On Raspberry Pi 3 / Zero W (and later Bluetooth models), disable Bluetooth first so the PL011 UART is freed as `/dev/ttyAMA0` — same `BALENA_HOST_CONFIG_dtoverlay="disable-bt"` fleet variable as for the RaspBee II under balenaOS, or `dtoverlay=disable-bt` in `config.txt` on Raspberry Pi OS.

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

The PiZiGate speaks the **ZiGate protocol, not deCONZ**. HuewizPi's `deconz` service expects a deCONZ-compatible coordinator (RaspBee II, ConBee II, …) on `/dev/ttyAMA0`; a PiZiGate will **not** work with deCONZ as-is. It needs ZiGate-speaking software (for example a ZiGate plugin or zigpy-zigate) driving `/dev/ttyAMA0` instead.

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

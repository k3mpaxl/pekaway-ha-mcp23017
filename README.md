<p align="center">
  <img src="https://raw.githubusercontent.com/k3mpaxl/pekaway-ha-mcp23017/main/custom_components/mcp23017/brand/icon@2x.png" width="120" alt="MCP23017 I/O Expander">
</p>

# MCP23017 I/O Expander for Home Assistant

**Eight inputs and eight relays from one chip, in one click.**

Add an MCP23017 on your I²C bus: its 8 inputs become binary sensors and its 8 outputs become switches. One I²C address, no YAML, no per-pin setup. The defaults match the Pekaway VAN PI CORE board. One of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integrations.

[![Add to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=k3mpaxl&repository=pekaway-ha-mcp23017&category=integration)

[![Release](https://img.shields.io/github/v/release/k3mpaxl/pekaway-ha-mcp23017)](https://github.com/k3mpaxl/pekaway-ha-mcp23017/releases)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.12-blue)](https://www.home-assistant.io/)

## Features

- **One-click setup** – enter the I²C address, all 16 entities appear
- **8 inputs** as binary sensors (pins 0–7, active-low by default)
- **8 outputs** as switches/relays (pins 8–15)
- Options: invert logic, pull mode, hardware sync
- Entity names can be changed in Home Assistant afterwards
- English and German UI

## Why you need it

| ❌ Without | ✅ With |
| :--- | :--- |
| One config entry per pin | One entry per chip, all 16 pins at once |
| Inputs and relays live outside Home Assistant | Buttons, contacts and relays in dashboards and automations |

## Supported hardware

| Hardware | Notes |
| :--- | :--- |
| MCP23017 on the I²C bus | default bus `1`, default address `0x20` (32) |
| Pekaway VAN PI CORE board | the defaults (active-low inputs, pull-ups on) match it |

Needs Home Assistant 2024.12 or newer, and on the Raspberry Pi `dtparam=i2c_vc=on`, `dtparam=i2c_arm=on` and the `i2c-dev` module – see the [VAN PI CORE setup guide](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant#raspberry-pi-einrichtung).

## Quick start

1. Click **Add to HACS** above (or HACS → ⋮ → *Custom repositories* → `https://github.com/k3mpaxl/pekaway-ha-mcp23017`, category *Integration*), download, restart Home Assistant.
2. **Settings → Devices & Services → Add integration → MCP23017**.
3. Enter the I²C address (default 32 = `0x20`) – done.

All 16 entities are created automatically:

- `Input 1` – `Input 8` (binary sensors, pins 0–7)
- `Relay 1` – `Relay 8` (switches, pins 8–15)

Rename or disable single entities under **Settings → Devices & Services → MCP23017 → Entities**.

## Options

After setup, click **Configure** on the integration:

| Option | Default | Description |
| :--- | :--- | :--- |
| **Invert input logic** | On (active-low) | Inverts the binary sensor reading. Keep it on for the VAN PI CORE board. |
| **Input pull mode** | UP | Internal pull-up or none for the input pins. |
| **Hardware sync** | On | Restores the relay states from the hardware after a restart. |

## Good to know

- This integration uses the domain `mcp23017`, the same as [jpcornil-git/HA-mcp23017](https://github.com/jpcornil-git/HA-mcp23017). **Install only one of the two.** If you come from that integration (one entry per pin), remove its entries and its HACS repository first, then add this one once per chip.

## Removal

1. **Settings → Devices & Services** → open the integration → **Delete**.
2. Optionally uninstall it in HACS.

## Credits

Based on [jpcornil-git/HA-mcp23017](https://github.com/jpcornil-git/HA-mcp23017), as carried on in [maxlin1's Pekaway repository](https://github.com/maxlin1/PekawayVANPICORE_homeassistant). All three projects are MIT licensed; the copyright notices are in [LICENSE](./LICENSE).

## License

MIT – see [LICENSE](./LICENSE).

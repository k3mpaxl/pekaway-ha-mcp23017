# MCP23017 Digital I/O Expander — Home Assistant Integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.10-blue)](https://www.home-assistant.io/)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml)

Control an **MCP23017** I/O expander via I²C — 8 binary sensor inputs and 8 relay switches.

> Part of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integration family.
>
> Based on the work of [jpcornil-git](https://github.com/jpcornil-git/HA-mcp23017).

## Features

- **One-click setup** — enter I²C address, all 16 entities are created automatically
- **8 inputs** as binary sensors (pins 0–7, active-low by default)
- **8 outputs** as switches/relays (pins 8–15)
- Configurable I²C address (default `0x20`)
- Options: invert logic, pull mode, hardware sync
- Entity names customizable in HA after setup

## Prerequisites

| | |
|---|---|
| **Hardware** | MCP23017 on I²C bus |
| **Raspberry Pi** | `dtparam=i2c_vc=on`, `dtparam=i2c_arm=on` and `i2c-dev` module in `config.txt` |
| **Home Assistant** | ≥ 2024.10 |

> See the [VAN PI CORE setup guide](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant#raspberry-pi-einrichtung) for detailed `config.txt` and I²C instructions.

## Installation via HACS

1. **HACS** → **Integrations** → three dots → **Custom repositories**
2. Add: `https://github.com/k3mpaxl/pekaway-ha-mcp23017` → **Integration**
3. Install **MCP23017 Digital I/O Expander**, restart Home Assistant.

## Setup

1. **Settings → Devices & Services → + Add Integration**
2. Search for **MCP23017**
3. Enter the I²C address (default 32 = `0x20`) — done!

All 16 entities are created automatically:
- `Input 1` – `Input 8` (binary sensors, pins 0–7)
- `Relay 1` – `Relay 8` (switches, pins 8–15)

Rename or disable individual entities via **Settings → Devices & Services → MCP23017 → Entities**.

## Options

After setup, click **Configure** on the integration to adjust:

| Option | Default | Description |
|---|---|---|
| **Invert input logic** | On (active-low) | Invert binary sensor reading. Enable for the VAN PI CORE board. |
| **Input pull mode** | UP | Internal pull-up or none for input pins. |
| **Hardware sync** | On | Restore relay states from hardware after restart. |

## Migration from v1.x

The previous version required adding each pin as a separate integration entry. Version 2.0 uses **one entry per MCP23017 chip** with all 16 pins configured automatically.

1. Remove all existing MCP23017 entries in **Settings → Devices & Services**
2. Re-add the integration — all entities will be recreated

## Removal

1. **Settings → Devices & Services** → click the integration → **Delete**
2. Optionally uninstall via HACS.

## License

MIT — see [LICENSE](./LICENSE).

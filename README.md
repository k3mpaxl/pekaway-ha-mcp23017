# MCP23017 Digital I/O Expander — Home Assistant Integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-%E2%89%A52024.10-blue)](https://www.home-assistant.io/)
[![Validate](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml/badge.svg)](https://github.com/k3mpaxl/pekaway-ha-mcp23017/actions/workflows/validate.yml)

Control an **MCP23017** I/O expander via I²C — 8 binary sensor inputs and 8 relay switches.

> Part of the [Pekaway VAN PI CORE](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant) integration family.
>
> Based on the work of [jpcornil-git](https://github.com/jpcornil-git/HA-mcp23017).

## Features

- **8 inputs** as binary sensors (pins 0–7)
- **8 outputs** as switches/relays (pins 8–15)
- Configurable I²C address (default `0x20`)
- User-defined pin names

## Prerequisites

| | |
|---|---|
| **Hardware** | MCP23017 on I²C bus |
| **Raspberry Pi** | `dtparam=i2c_vc=on`, `dtparam=i2c_arm=on` and `i2c-dev` module in `config.txt` |
| **Home Assistant** | ≥ 2024.10 |

> See the [VAN PI CORE setup guide](https://github.com/k3mpaxl/pekaway-vanpi-homeassistant#2-configtxt-anpassen) for detailed `config.txt` and I²C instructions.

## Installation via HACS

1. **HACS** → **Integrations** → three dots → **Custom repositories**
2. Add: `https://github.com/k3mpaxl/pekaway-ha-mcp23017` → **Integration**
3. Install **MCP23017 Digital I/O Expander**, restart Home Assistant.

## Setup

1. **Settings → Devices & Services → + Add Integration**
2. Search for **MCP23017**
3. Enter I²C address
4. Configure pin names for inputs and outputs.

## Removal

1. **Settings → Devices & Services** → click the integration → **Delete**
2. Optionally uninstall via HACS.

## License

MIT — see [LICENSE](./LICENSE).

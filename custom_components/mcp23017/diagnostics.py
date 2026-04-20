"""Diagnostics for the MCP23017 integration."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    domain_data = hass.data.get(DOMAIN, {})
    components = {
        f"0x{addr:02x}": {
            "unique_id": comp.unique_id,
            "is_alive": comp.is_alive(),
            "has_no_entities": comp.has_no_entities,
        }
        for addr, comp in domain_data.items()
    }
    return {
        "entry": {
            "title": entry.title,
            "data": dict(entry.data),
            "options": dict(entry.options),
        },
        "components": components,
    }

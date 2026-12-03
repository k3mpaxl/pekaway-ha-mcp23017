"""Tests for the MCP23017 integration: config flow, options flow, setup."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.mcp23017.const import (
    CONF_HW_SYNC,
    CONF_I2C_ADDRESS,
    CONF_INVERT_LOGIC,
    CONF_PULL_MODE,
    DOMAIN,
    MODE_DOWN,
    MODE_UP,
)

ADDRESS = 0x20


class FakeChip:
    """Stands in for the MCP23017 driver (no I2C bus in the test run)."""

    def __init__(self, bus: int, address: int) -> None:
        self._address = address
        self.pins: dict[int, bool] = {}
        self.entities: dict[int, object] = {}
        self.polling = False

    @property
    def address(self) -> int:
        return self._address

    @property
    def unique_id(self) -> str:
        return f"{DOMAIN}-0x{self._address:02x}"

    def is_alive(self) -> bool:
        return self.polling

    def start_polling(self) -> None:
        self.polling = True

    def stop_polling(self) -> None:
        self.polling = False

    def set_input(self, pin: int, is_input: bool) -> None:
        return

    def set_pullup(self, pin: int, is_pullup: bool) -> None:
        return

    def set_pin_value(self, pin: int, value: bool) -> None:
        self.pins[pin] = value

    def get_pin_value(self, pin: int) -> bool:
        return self.pins.get(pin, False)

    def register_entity(self, entity: object) -> bool:
        self.entities[entity.pin] = entity
        return True

    def unregister_entity(self, pin: int) -> None:
        self.entities.pop(pin, None)


def _entry(**options: object) -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        version=2,
        unique_id=f"{DOMAIN}-0x{ADDRESS:02x}",
        title="MCP23017 @ 0x20",
        data={CONF_I2C_ADDRESS: ADDRESS},
        options=options,
    )


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """The user enters the I2C address and gets an entry with default options."""
    with patch("custom_components.mcp23017.config_flow.i2c_device_exist", return_value=True):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        assert result["type"] is FlowResultType.FORM

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_I2C_ADDRESS: ADDRESS}
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_I2C_ADDRESS: ADDRESS}
    assert result["options"] == {
        CONF_INVERT_LOGIC: True,
        CONF_PULL_MODE: MODE_UP,
        CONF_HW_SYNC: True,
    }


async def test_user_flow_without_device_shows_error(hass: HomeAssistant) -> None:
    """No chip at the address: the form comes back with an error."""
    with patch("custom_components.mcp23017.config_flow.i2c_device_exist", return_value=False):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_I2C_ADDRESS: ADDRESS}
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_address"}


async def test_user_flow_aborts_for_known_chip(hass: HomeAssistant) -> None:
    """The same chip cannot be added twice."""
    _entry().add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    with patch("custom_components.mcp23017.config_flow.i2c_device_exist", return_value=True):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_I2C_ADDRESS: ADDRESS}
        )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_options_flow_saves_options(hass: HomeAssistant) -> None:
    """Regression: the options dialog must open on current Home Assistant.

    The handler used to assign ``self.config_entry`` itself, which Home
    Assistant stopped allowing in 2025.12.
    """
    entry = _entry(
        **{CONF_INVERT_LOGIC: True, CONF_PULL_MODE: MODE_UP, CONF_HW_SYNC: True}
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_INVERT_LOGIC: False, CONF_PULL_MODE: MODE_DOWN, CONF_HW_SYNC: False},
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {
        CONF_INVERT_LOGIC: False,
        CONF_PULL_MODE: MODE_DOWN,
        CONF_HW_SYNC: False,
    }


async def test_setup_creates_entities_and_unloads(hass: HomeAssistant) -> None:
    """Setup creates 8 inputs and 8 relays; a relay switches the pin; unload cleans up."""
    entry = _entry(
        **{CONF_INVERT_LOGIC: True, CONF_PULL_MODE: MODE_UP, CONF_HW_SYNC: True}
    )
    entry.add_to_hass(hass)

    with patch("custom_components.mcp23017.MCP23017", FakeChip):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert entry.state is ConfigEntryState.LOADED
        inputs = hass.states.async_entity_ids("binary_sensor")
        relays = hass.states.async_entity_ids("switch")
        assert len(inputs) == 8
        assert len(relays) == 8

        chip = hass.data[DOMAIN][ADDRESS]
        assert chip.polling

        relay = next(e for e in relays if e.endswith("relay_1"))
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": relay}, blocking=True
        )
        assert chip.pins[8] is True
        assert hass.states.get(relay).state == "on"

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.NOT_LOADED
    assert ADDRESS not in hass.data[DOMAIN]
    assert not chip.polling

"""Platform for MCP23017 switches (pins 8-15)."""

import logging

from homeassistant.components.switch import SwitchEntity

from .const import (
    CONF_HW_SYNC,
    CONF_I2C_ADDRESS,
    DEFAULT_HW_SYNC,
    DOMAIN,
    NUM_INPUTS,
    NUM_OUTPUTS,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Set up MCP23017 switch entities for pins 8-15."""
    i2c_address = config_entry.data[CONF_I2C_ADDRESS]
    component = hass.data[DOMAIN].get(i2c_address)
    if not component:
        return

    hw_sync = config_entry.options.get(CONF_HW_SYNC, DEFAULT_HW_SYNC)

    entities = [
        MCP23017Switch(component, i2c_address, pin, hw_sync)
        for pin in range(NUM_INPUTS, NUM_INPUTS + NUM_OUTPUTS)
    ]
    async_add_entities(entities)


class MCP23017Switch(SwitchEntity):
    """Switch for an MCP23017 output pin."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:electric-switch"

    def __init__(self, component, i2c_address, pin, hw_sync):
        """Initialize the switch."""
        self._component = component
        self._i2c_address = i2c_address
        self._pin = pin
        self._hw_sync = hw_sync
        self._state = False

        self._attr_name = f"Relay {pin - NUM_INPUTS + 1}"
        self._attr_unique_id = f"{component.unique_id}-0x{pin:02x}"

    @property
    def is_on(self):
        """Return true if the switch is on."""
        return self._state

    @property
    def pin(self):
        """Return the pin number."""
        return self._pin

    @property
    def address(self):
        """Return the I2C address."""
        return self._i2c_address

    @property
    def device_info(self):
        """Return device info."""
        return {"identifiers": {(DOMAIN, self._i2c_address)}}

    async def async_added_to_hass(self):
        """Register with the MCP23017 component."""
        await self.hass.async_add_executor_job(self._configure)

    async def async_will_remove_from_hass(self):
        """Unregister from the MCP23017 component."""
        await self.hass.async_add_executor_job(
            self._component.unregister_entity, self._pin
        )

    def _configure(self):
        """Configure the pin as output and register with the hardware."""
        if not self._hw_sync:
            self._component.set_pin_value(self._pin, False)
        self._component.set_input(self._pin, False)
        self._state = self._component.get_pin_value(self._pin)
        self._component.register_entity(self)

    async def async_turn_on(self, **kwargs):
        """Turn the relay on."""
        await self.hass.async_add_executor_job(
            self._component.set_pin_value, self._pin, True
        )
        self._state = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        """Turn the relay off."""
        await self.hass.async_add_executor_job(
            self._component.set_pin_value, self._pin, False
        )
        self._state = False
        self.async_write_ha_state()

    def unsubscribe_update_listener(self):
        """No-op (required by MCP23017.unregister_entity)."""

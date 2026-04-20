"""Platform for MCP23017 binary sensors (pins 0-7)."""

import logging

from homeassistant.components.binary_sensor import BinarySensorEntity

from .const import (
    CONF_I2C_ADDRESS,
    CONF_INVERT_LOGIC,
    CONF_PULL_MODE,
    DEFAULT_INVERT_LOGIC,
    DEFAULT_PULL_MODE,
    DOMAIN,
    MODE_UP,
    NUM_INPUTS,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Set up MCP23017 binary sensor entities for pins 0-7."""
    i2c_address = config_entry.data[CONF_I2C_ADDRESS]
    component = hass.data[DOMAIN].get(i2c_address)
    if not component:
        return

    invert = config_entry.options.get(CONF_INVERT_LOGIC, DEFAULT_INVERT_LOGIC)
    pull_mode = config_entry.options.get(CONF_PULL_MODE, DEFAULT_PULL_MODE)

    entities = [
        MCP23017BinarySensor(component, i2c_address, pin, invert, pull_mode)
        for pin in range(NUM_INPUTS)
    ]
    async_add_entities(entities)


class MCP23017BinarySensor(BinarySensorEntity):
    """Binary sensor for an MCP23017 input pin."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:electric-switch"

    def __init__(self, component, i2c_address, pin, invert_logic, pull_mode):
        """Initialize the binary sensor."""
        self._component = component
        self._i2c_address = i2c_address
        self._pin = pin
        self._invert_logic = invert_logic
        self._pull_mode = pull_mode
        self._state = None

        self._attr_name = f"Input {pin + 1}"
        self._attr_unique_id = f"{component.unique_id}-0x{pin:02x}"

    @property
    def is_on(self):
        """Return true if the input is active."""
        if self._state is None:
            return None
        return self._state != self._invert_logic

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
        """Configure the pin as input and register with the hardware."""
        self._component.set_input(self._pin, True)
        self._component.set_pullup(self._pin, self._pull_mode == MODE_UP)
        self._component.register_entity(self)

    def push_update(self, state):
        """Handle state update from the polling thread."""
        self._state = state
        self.hass.loop.call_soon_threadsafe(self.async_write_ha_state)

    def unsubscribe_update_listener(self):
        """No-op (required by MCP23017.unregister_entity)."""

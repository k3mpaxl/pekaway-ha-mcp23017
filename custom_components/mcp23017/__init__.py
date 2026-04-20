"""Support for I2C MCP23017 chip."""

import asyncio
import functools
import logging
import threading
import time

import smbus2

from homeassistant.const import EVENT_HOMEASSISTANT_START, EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.helpers import device_registry

from .const import (
    CONF_HW_SYNC,
    CONF_I2C_ADDRESS,
    CONF_INVERT_LOGIC,
    CONF_PULL_MODE,
    DEFAULT_HW_SYNC,
    DEFAULT_I2C_BUS,
    DEFAULT_INVERT_LOGIC,
    DEFAULT_PULL_MODE,
    DEFAULT_SCAN_RATE,
    DOMAIN,
)

# MCP23017 Register Map (IOCON.BANK = 1, MCP23008-compatible)
IODIRA = 0x00
IODIRB = 0x10
IPOLA = 0x01
IPOLB = 0x11
GPINTENA = 0x02
GPINTENB = 0x12
DEFVALA = 0x03
DEFVALB = 0x13
INTCONA = 0x04
INTCONB = 0x14
IOCONA = 0x05
IOCONB = 0x15
GPPUA = 0x06
GPPUB = 0x16
INTFA = 0x07
INTFB = 0x17
INTCAPA = 0x08
INTCAPB = 0x18
GPIOA = 0x09
GPIOB = 0x19
OLATA = 0x0a
OLATB = 0x1a

# Register address used to toggle IOCON.BANK to 1 (only mapped when BANK is 0)
IOCON_REMAP = 0x0b

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SWITCH]

MCP23017_DATA_LOCK = asyncio.Lock()


def i2c_device_exist(address):
    """Check if an I2C device exists at the given address."""
    try:
        bus = smbus2.SMBus(DEFAULT_I2C_BUS)
        try:
            bus.read_byte(address)
            return True
        finally:
            bus.close()
    except (FileNotFoundError, OSError):
        return False


async def async_setup(hass, config):
    """Set up the component."""
    hass.data.setdefault(DOMAIN, {})

    def start_polling(event):
        for component in hass.data[DOMAIN].values():
            if not component.is_alive():
                component.start_polling()

    def stop_polling(event):
        for component in hass.data[DOMAIN].values():
            if component.is_alive():
                component.stop_polling()

    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_START, start_polling)
    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop_polling)

    return True


async def async_setup_entry(hass, config_entry):
    """Set up the MCP23017 from a config entry."""
    i2c_address = config_entry.data[CONF_I2C_ADDRESS]

    async with MCP23017_DATA_LOCK:
        if i2c_address not in hass.data[DOMAIN]:
            try:
                component = await hass.async_add_executor_job(
                    functools.partial(MCP23017, DEFAULT_I2C_BUS, i2c_address)
                )
            except ValueError as err:
                _LOGGER.error(
                    "Failed to initialize MCP23017 at 0x%02x: %s",
                    i2c_address,
                    err,
                )
                return False

            hass.data[DOMAIN][i2c_address] = component

            if hass.is_running:
                component.start_polling()

            devices = device_registry.async_get(hass)
            devices.async_get_or_create(
                config_entry_id=config_entry.entry_id,
                identifiers={(DOMAIN, i2c_address)},
                manufacturer="Microchip",
                model="MCP23017",
                name=f"MCP23017 @ 0x{i2c_address:02x}",
            )

    # Set default options if not yet set
    if not config_entry.options:
        hass.config_entries.async_update_entry(
            config_entry,
            options={
                CONF_INVERT_LOGIC: DEFAULT_INVERT_LOGIC,
                CONF_PULL_MODE: DEFAULT_PULL_MODE,
                CONF_HW_SYNC: DEFAULT_HW_SYNC,
            },
        )

    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)

    config_entry.async_on_unload(
        config_entry.add_update_listener(_async_options_updated)
    )

    return True


async def _async_options_updated(hass, config_entry):
    """Handle options update by reloading the entry."""
    await hass.config_entries.async_reload(config_entry.entry_id)


async def async_unload_entry(hass, config_entry):
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(
        config_entry, PLATFORMS
    )

    if unload_ok:
        i2c_address = config_entry.data[CONF_I2C_ADDRESS]
        async with MCP23017_DATA_LOCK:
            if i2c_address in hass.data[DOMAIN]:
                component = hass.data[DOMAIN].pop(i2c_address)
                if component.is_alive():
                    await hass.async_add_executor_job(component.stop_polling)
                _LOGGER.info(
                    "MCP23017 @ 0x%02x component destroyed", i2c_address
                )

    return unload_ok


async def async_migrate_entry(hass, config_entry):
    """Migrate old config entry."""
    if config_entry.version < 2:
        _LOGGER.error(
            "Cannot migrate MCP23017 config entry v%d. "
            "Please remove and re-add the integration.",
            config_entry.version,
        )
        return False
    return True


class MCP23017(threading.Thread):
    """MCP23017 device driver."""

    def __init__(self, bus, address):
        """Create a MCP23017 instance at {address} on I2C {bus}."""
        self._address = address

        # Check device presence
        try:
            self._bus = smbus2.SMBus(bus)
            self._bus.read_byte(self._address)
        except (FileNotFoundError, OSError) as error:
            _LOGGER.error(
                "Unable to access %s (%s)",
                self.unique_id,
                error,
            )
            raise ValueError(error) from error

        # Change register map (IOCON.BANK = 1) to support/make it compatible with MCP23008
        # - Note: when BANK is already set to 1, e.g. HA restart without power cycle,
        #   IOCON_REMAP address is not mapped and write is ignored
        self[IOCON_REMAP] = self[IOCON_REMAP] | 0x80

        self._device_lock = threading.Lock()
        self._run = False
        self._cache = {
            "IODIR": (self[IODIRB] << 8) + self[IODIRA],
            "GPPU": (self[GPPUB] << 8) + self[GPPUA],
            "GPIO": (self[GPIOB] << 8) + self[GPIOA],
            "OLAT": (self[OLATB] << 8) + self[OLATA],
        }
        self._entities = [None for i in range(16)]
        self._update_bitmap = 0

        threading.Thread.__init__(self, name=self.unique_id)

        _LOGGER.info("%s device created", self.unique_id)

    def __enter__(self):
        """Lock access to device (with statement)."""
        self._device_lock.acquire()
        return self

    def __exit__(self, exception_type, exception_value, exception_traceback):
        """Unlock access to device (with statement)."""
        self._device_lock.release()
        return False

    def __setitem__(self, register, value):
        """Set MCP23017 {register} to {value}."""
        self._bus.write_byte_data(self._address, register, value)

    def __getitem__(self, register):
        """Get value of MCP23017 {register}."""
        data = self._bus.read_byte_data(self._address, register)
        return data

    def _get_register_value(self, register, bit):
        """Get MCP23017 {bit} of {register}."""
        if bit < 8:
            value = self[globals()[register + "A"]] & 0xFF
            self._cache[register] = self._cache[register] & 0xFF00 | value
        else:
            value = self[globals()[register + "B"]] & 0xFF
            self._cache[register] = self._cache[register] & 0x00FF | (value << 8)

        return bool(self._cache[register] & (1 << bit))

    def _set_register_value(self, register, bit, value):
        """Set MCP23017 {bit} of {register} to {value}."""
        cache_old = self._cache[register]
        if value:
            self._cache[register] |= (1 << bit) & 0xFFFF
        else:
            self._cache[register] &= ~(1 << bit) & 0xFFFF
        if cache_old != self._cache[register]:
            if bit < 8:
                self[globals()[register + "A"]] = self._cache[register] & 0xFF
            else:
                self[globals()[register + "B"]] = (self._cache[register] >> 8) & 0xFF

    @property
    def address(self):
        """Return device address."""
        return self._address

    @property
    def unique_id(self):
        """Return component unique id."""
        return f"{DOMAIN}-0x{self.address:02x}"

    @property
    def has_no_entities(self):
        """Check if there are no more entities attached."""
        return not any(self._entities)

    # -- Called from HA thread pool

    def get_pin_value(self, pin):
        """Get MCP23017 GPIO[{pin}] value."""
        with self:
            return self._get_register_value("GPIO", pin)

    def set_pin_value(self, pin, value):
        """Set MCP23017 GPIO[{pin}] to {value}."""
        with self:
            self._set_register_value("OLAT", pin, value)

    def set_input(self, pin, is_input):
        """Set MCP23017 GPIO[{pin}] as input."""
        with self:
            self._set_register_value("IODIR", pin, is_input)

    def set_pullup(self, pin, is_pullup):
        """Set MCP23017 GPIO[{pin}] as pullup."""
        with self:
            self._set_register_value("GPPU", pin, is_pullup)

    def register_entity(self, entity):
        """Register entity to this device instance."""
        with self:
            self._entities[entity.pin] = entity

            # Trigger a callback to update initial state
            self._update_bitmap |= (1 << entity.pin) & 0xFFFF

            _LOGGER.info(
                "%s(pin %d:'%s') attached to %s",
                type(entity).__name__,
                entity.pin,
                entity.name,
                self.unique_id,
            )

        return True

    def unregister_entity(self, pin_number):
        """Unregister entity from the device."""
        with self:
            entity = self._entities[pin_number]
            if entity is not None:
                entity.unsubscribe_update_listener()
                self._entities[pin_number] = None

                _LOGGER.info(
                    "%s(pin %d:'%s') removed from %s",
                    type(entity).__name__,
                    entity.pin,
                    entity.name,
                    self.unique_id,
                )

    # -- Threading components

    def start_polling(self):
        """Start polling thread."""
        self._run = True
        self.start()

    def stop_polling(self):
        """Stop polling thread."""
        self._run = False
        self.join()

    def run(self):
        """Poll all ports once and call corresponding callback if a change is detected."""

        _LOGGER.info("%s start polling thread", self.unique_id)

        while self._run:
            with self:
                # Read pin values for bank A and B from device only if there are associated callbacks
                input_state = self._cache["GPIO"]
                if any(
                    hasattr(entity, "push_update") for entity in self._entities[0:8]
                ):
                    input_state = input_state & 0xFF00 | self[GPIOA]
                if any(
                    hasattr(entity, "push_update") for entity in self._entities[8:16]
                ):
                    input_state = input_state & 0x00FF | (self[GPIOB] << 8)

                # Check pin values that changed and update input cache
                self._update_bitmap = self._update_bitmap | (
                    input_state ^ self._cache["GPIO"]
                )
                self._cache["GPIO"] = input_state
                # Call callback functions only for pin that changed
                for pin in range(16):
                    if (self._update_bitmap & 0x1) and hasattr(
                        self._entities[pin], "push_update"
                    ):
                        self._entities[pin].push_update(bool(input_state & 0x1))
                    input_state >>= 1
                    self._update_bitmap >>= 1

            time.sleep(DEFAULT_SCAN_RATE)

        _LOGGER.info("%s stop polling thread", self.unique_id)

"""Config flow for MCP23017 component."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from . import i2c_device_exist
from .const import (
    CONF_HW_SYNC,
    CONF_I2C_ADDRESS,
    CONF_INVERT_LOGIC,
    CONF_PULL_MODE,
    DEFAULT_HW_SYNC,
    DEFAULT_I2C_ADDRESS,
    DEFAULT_INVERT_LOGIC,
    DEFAULT_PULL_MODE,
    DOMAIN,
    MODE_DOWN,
    MODE_UP,
)


class Mcp23017ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """MCP23017 config flow."""

    VERSION = 2

    async def async_step_user(self, user_input=None):
        """Set up MCP23017 by I2C address."""
        errors: dict[str, str] = {}

        if user_input is not None:
            address = user_input[CONF_I2C_ADDRESS]

            await self.async_set_unique_id(f"{DOMAIN}-0x{address:02x}")
            self._abort_if_unique_id_configured()

            exists = await self.hass.async_add_executor_job(
                i2c_device_exist, address
            )
            if exists:
                return self.async_create_entry(
                    title=f"MCP23017 @ 0x{address:02x}",
                    data={CONF_I2C_ADDRESS: address},
                    options={
                        CONF_INVERT_LOGIC: DEFAULT_INVERT_LOGIC,
                        CONF_PULL_MODE: DEFAULT_PULL_MODE,
                        CONF_HW_SYNC: DEFAULT_HW_SYNC,
                    },
                )
            errors["base"] = "invalid_address"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_I2C_ADDRESS, default=DEFAULT_I2C_ADDRESS
                    ): vol.All(vol.Coerce(int), vol.Range(min=0, max=127)),
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Add support for config flow options."""
        return Mcp23017OptionsFlowHandler()


class Mcp23017OptionsFlowHandler(config_entries.OptionsFlow):
    """MCP23017 config flow options.

    Home Assistant provides ``self.config_entry`` itself since 2024.12;
    assigning it explicitly raises an error since 2025.12.
    """

    async def async_step_init(self, user_input=None):
        """Manage device options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_INVERT_LOGIC,
                        default=self.config_entry.options.get(
                            CONF_INVERT_LOGIC, DEFAULT_INVERT_LOGIC
                        ),
                    ): bool,
                    vol.Optional(
                        CONF_PULL_MODE,
                        default=self.config_entry.options.get(
                            CONF_PULL_MODE, DEFAULT_PULL_MODE
                        ),
                    ): vol.In([MODE_UP, MODE_DOWN]),
                    vol.Optional(
                        CONF_HW_SYNC,
                        default=self.config_entry.options.get(
                            CONF_HW_SYNC, DEFAULT_HW_SYNC
                        ),
                    ): bool,
                }
            ),
        )

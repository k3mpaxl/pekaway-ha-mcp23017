"""Constants for MCP23017 integration."""

DOMAIN = "mcp23017"

MODE_UP = "UP"
MODE_DOWN = "NONE"

CONF_I2C_ADDRESS = "i2c_address"
CONF_INVERT_LOGIC = "invert_logic"
CONF_PULL_MODE = "pull_mode"
CONF_HW_SYNC = "hw_sync"

DEFAULT_SCAN_RATE = 0.1  # seconds
DEFAULT_I2C_BUS = 1  # use /dev/i2c-{DEFAULT_I2C_BUS}
DEFAULT_I2C_ADDRESS = 0x20

DEFAULT_INVERT_LOGIC = True  # VAN PI CORE inputs are active-low
DEFAULT_PULL_MODE = MODE_UP
DEFAULT_HW_SYNC = True

NUM_INPUTS = 8   # pins 0-7: binary sensors
NUM_OUTPUTS = 8  # pins 8-15: switches/relays

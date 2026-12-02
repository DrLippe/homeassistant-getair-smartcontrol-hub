"""Constants for the getAir SmartControl Hub integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "smartcontrol_hub"
INTEGRATION_NAME: Final = "getAir SmartControl Hub"
MANUFACTURER: Final = "getAir"
MODEL: Final = "SmartControl Hub"

DISCOVERY_PORT: Final = 9987
CONTROL_PORT: Final = 9986
DEFAULT_PORT: Final = CONTROL_PORT
UPDATE_INTERVAL: Final = timedelta(seconds=15)

# The hardware accepts floating-point speeds; zero switches a zone off.
MIN_STAGE: Final = 0.5
MAX_STAGE: Final = 4.0
DEFAULT_STAGE: Final = 2.0

# Object framework properties.
PID_OBJ_UUID: Final = 0x1001
PID_OBJ_ADDR: Final = 0x1002

# Properties exposed by controllable ventilation zones.
PID_NAME: Final = 0x2004
PID_SPEED: Final = 0x2011
PID_MODE: Final = 0x2020
PID_TARGET_TEMP: Final = 0x2030
PID_HUMIDITY: Final = 0x1040
PID_TEMPERATURE: Final = 0x1042

# Properties exposed by the hub/system object.
PID_SYS_RUN_HOURS: Final = 0x1005
PID_SYS_FIRMWARE: Final = 0x2101
PID_SYS_PRESSURE: Final = 0x1041
PID_SYS_AIR_QUALITY: Final = 0x1043
PID_SYS_IAQ_ACCURACY: Final = 0x1044

IAQ_ACCURACY_STATES: Final[dict[int, str]] = {
    0: "run_in",
    1: "calibration_required",
    2: "calibrating",
    3: "calibrated",
}

VENTILATION_MODES: Final[dict[str, int]] = {
    "exhaust": 0x00,
    "supply": 0x01,
    "alternating": 0x02,
}
VENTILATION_MODES_REVERSE: Final[dict[int, str]] = {
    value: key for key, value in VENTILATION_MODES.items()
}

# The final UUID byte distinguishes system and ventilation-zone objects.
ZONE_UUID_BASE: Final = bytes.fromhex("abbc92414886407f8e36e26d0b6477")
ZONE_UUID_LAST_RANGE: Final = range(0x6C, 0x74)

# Local Flake property IDs extracted from SmartControl Android model annotations.
PID_ZONE_NUMBER: Final = 0x2019
PID_ZONE_RUN_HOURS: Final = 0x2005
PID_FILTER_CHANGE_HOURS: Final = 0x2006
PID_TARGET_HUMIDITY: Final = 0x2031
PID_USE_VOC: Final = 0x2032
PID_SILENT_AUTOMATIC: Final = 0x2033
PID_TIME_PROFILE: Final = 0x2050
PID_DEADLINE: Final = 0x2021
PID_LOCAL_HUMIDITY: Final = 0x2040
PID_LOCAL_PRESSURE: Final = 0x2041
PID_LOCAL_TEMPERATURE: Final = 0x2042
PID_LOCAL_AIR_QUALITY: Final = 0x2043
PID_LOCAL_IAQ_ACCURACY: Final = 0x2044
PID_ZONE_COUNT: Final = 0x2002
PID_MODE_LOCK: Final = 0x2007
PID_NOTIFICATION: Final = 0x2008

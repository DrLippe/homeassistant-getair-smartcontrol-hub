"""Native fan-stage and target-temperature controls for SmartControl zones."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MAX_STAGE, MIN_STAGE
from .coordinator import SmartControlCoordinator
from .entity import SmartControlZoneEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up exact-stage and temperature controls for every known zone."""
    coordinator: SmartControlCoordinator = hass.data[DOMAIN][entry.entry_id]
    known_names: set[str] = set()

    @callback
    def async_add_new_zones() -> None:
        new_names = set(coordinator.data["zones"]) - known_names
        if new_names:
            entities: list[NumberEntity] = []
            for name in sorted(new_names):
                entities.append(SmartControlFanStage(coordinator, name))
                entities.append(SmartControlTargetTemperature(coordinator, name))
            async_add_entities(entities)
            known_names.update(new_names)

    async_add_new_zones()
    entry.async_on_unload(coordinator.async_add_listener(async_add_new_zones))


class SmartControlFanStage(SmartControlZoneEntity, NumberEntity):
    """Allow an exact native stage, such as 1.6, to be selected directly."""

    _attr_translation_key = "fan_stage"
    _attr_native_min_value = MIN_STAGE
    _attr_native_max_value = MAX_STAGE
    _attr_native_step = 0.1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: SmartControlCoordinator, name: str) -> None:
        """Initialize the native-speed control."""
        super().__init__(coordinator, name)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_zone_{name}_fan_stage"

    @property
    def native_value(self) -> float | None:
        """Return the exact hardware speed, or unknown when the zone is off."""
        speed = self._zone.get("speed")
        return round(speed, 1) if speed is not None and speed >= MIN_STAGE else None

    async def async_set_native_value(self, value: float) -> None:
        """Write the selected floating-point speed without integer rounding."""
        await self.coordinator.async_set_stage(self._zone_key, value)


class SmartControlTargetTemperature(SmartControlZoneEntity, NumberEntity):
    """Expose the target temperature configured for a ventilation zone."""

    _attr_translation_key = "target_temperature"
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = 15.0
    _attr_native_max_value = 30.0
    _attr_native_step = 0.5
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: SmartControlCoordinator, name: str) -> None:
        """Initialize the target-temperature control."""
        super().__init__(coordinator, name)
        self._attr_unique_id = (
            f"{coordinator.entry.entry_id}_zone_{name}_target_temperature"
        )

    @property
    def native_value(self) -> float | None:
        """Return the current target temperature."""
        return self._zone.get("target_temp")

    async def async_set_native_value(self, value: float) -> None:
        """Write a new zone target temperature."""
        await self.coordinator.async_set_target_temperature(self._zone_key, value)

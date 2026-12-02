"""Environmental and diagnostic sensors for SmartControl hubs and zones."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, IAQ_ACCURACY_STATES
from .coordinator import SmartControlCoordinator
from .entity import SmartControlEntity, SmartControlZoneEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class SmartControlSensorDescription(SensorEntityDescription):
    """Describe how one hub or zone value is converted into a sensor state."""

    value_fn: Callable[[Mapping[str, Any]], float | int | str | None]


ZONE_SENSORS: tuple[SmartControlSensorDescription, ...] = (
    SmartControlSensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda state: state.get("temperature"),
    ),
    SmartControlSensorDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda state: state.get("humidity"),
    ),
    SmartControlSensorDescription(
        key="air_quality",
        name="Luftqualität",
        device_class=SensorDeviceClass.AQI,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("air_quality"),
    ),
    SmartControlSensorDescription(
        key="run_hours",
        name="Betriebsstunden",
        native_unit_of_measurement=UnitOfTime.HOURS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("run_hours"),
    ),
    SmartControlSensorDescription(
        key="filter_change_hours",
        name="Betriebsstunden beim letzten Filterwechsel",
        native_unit_of_measurement=UnitOfTime.HOURS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("filter_change_hours"),
    ),
    SmartControlSensorDescription(
        key="target_humidity",
        name="Soll-Luftfeuchtigkeit",
        native_unit_of_measurement=PERCENTAGE,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("target_humidity"),
    ),
    SmartControlSensorDescription(
        key="zone_number",
        name="Zonennummer",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("zone_number"),
    ),
    SmartControlSensorDescription(
        key="time_profile",
        name="Zeitprofil",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("time_profile"),
    ),
    SmartControlSensorDescription(
        key="use_voc",
        name="VOC-Automatik",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("use_voc"),
    ),
    SmartControlSensorDescription(
        key="silent_automatic",
        name="Leise Automatik",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("silent_automatic"),
    ),
    SmartControlSensorDescription(
        key="iaq_accuracy",
        name="Luftqualität Genauigkeit",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("iaq_accuracy"),
    ),
)

SYSTEM_SENSORS: tuple[SmartControlSensorDescription, ...] = (
    SmartControlSensorDescription(
        key="air_quality",
        translation_key="air_quality",
        device_class=SensorDeviceClass.AQI,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda state: state.get("air_quality"),
    ),
    SmartControlSensorDescription(
        key="pressure",
        translation_key="pressure",
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        native_unit_of_measurement=UnitOfPressure.HPA,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda state: state.get("pressure"),
    ),
    SmartControlSensorDescription(
        key="run_hours",
        translation_key="run_hours",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("run_hours"),
    ),
    SmartControlSensorDescription(
        key="iaq_accuracy",
        translation_key="iaq_accuracy",
        device_class=SensorDeviceClass.ENUM,
        options=list(IAQ_ACCURACY_STATES.values()),
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: IAQ_ACCURACY_STATES.get(state.get("iaq_accuracy")),
    ),
    SmartControlSensorDescription(
        key="zone_count",
        name="Zonenanzahl",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("zone_count"),
    ),
    SmartControlSensorDescription(
        key="mode_lock",
        name="Modussperre",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("mode_lock"),
    ),
    SmartControlSensorDescription(
        key="notification",
        name="Systemmeldung",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda state: state.get("notification"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up system-wide sensors and dynamically manage zone sensors."""
    coordinator: SmartControlCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        SmartControlSystemSensor(coordinator, description)
        for description in SYSTEM_SENSORS
    )
    async_add_entities([SmartControlFilterPerformance(coordinator)])
    known_names: set[str] = set()

    @callback
    def async_add_new_zones() -> None:
        new_names = set(coordinator.data["zones"]) - known_names
        if new_names:
            async_add_entities(
                SmartControlZoneSensor(coordinator, name, description)
                for name in sorted(new_names)
                for description in ZONE_SENSORS
            )
            known_names.update(new_names)

    async_add_new_zones()
    entry.async_on_unload(coordinator.async_add_listener(async_add_new_zones))


class SmartControlZoneSensor(SmartControlZoneEntity, SensorEntity):
    """Represent an environmental measurement in one ventilation zone."""

    entity_description: SmartControlSensorDescription

    def __init__(
        self,
        coordinator: SmartControlCoordinator,
        name: str,
        description: SmartControlSensorDescription,
    ) -> None:
        """Initialize a zone sensor with a stable unique identifier."""
        super().__init__(coordinator, name)
        self.entity_description = description
        self._attr_unique_id = (
            f"{coordinator.entry.entry_id}_zone_{name}_{description.key}"
        )

    @property
    def native_value(self) -> float | int | str | None:
        """Read the current value from the coordinated zone snapshot."""
        return self.entity_description.value_fn(self._zone)


class SmartControlSystemSensor(SmartControlEntity, SensorEntity):
    """Represent a hub-wide environmental or diagnostic measurement."""

    entity_description: SmartControlSensorDescription

    def __init__(
        self,
        coordinator: SmartControlCoordinator,
        description: SmartControlSensorDescription,
    ) -> None:
        """Initialize a system sensor with a stable unique identifier."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = (
            f"{coordinator.entry.entry_id}_system_{description.key}"
        )

    @property
    def native_value(self) -> float | int | str | None:
        """Read the current value from the coordinated hub snapshot."""
        return self.entity_description.value_fn(self.coordinator.data["system"])


class SmartControlFilterPerformance(SmartControlEntity, SensorEntity):
    """System-wide remaining filter life, based on the most-used zone."""

    _attr_name = "Filterleistung"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_icon = "mdi:air-filter"
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator: SmartControlCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_system_filter_performance"

    @property
    def native_value(self) -> float | None:
        ages = []
        for zone in self.coordinator.data["zones"].values():
            hours = zone.get("run_hours")
            last = zone.get("filter_change_hours")
            if hours is None or last is None:
                return None
            ages.append(max(0, hours - last))
        if not ages:
            return None
        return max(0.0, 100.0 - max(ages) * 100.0 / 2190)

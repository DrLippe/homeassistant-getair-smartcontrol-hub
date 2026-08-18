"""Fan entities for SmartControl ventilation zones."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import percentage_to_stage, stage_to_percentage
from .const import DEFAULT_STAGE, DOMAIN
from .coordinator import SmartControlCoordinator
from .entity import SmartControlZoneEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up current zones and add subsequently discovered zones."""
    coordinator: SmartControlCoordinator = hass.data[DOMAIN][entry.entry_id]
    known_addresses: set[int] = set()

    @callback
    def async_add_new_zones() -> None:
        new_addresses = set(coordinator.data["zones"]) - known_addresses
        if new_addresses:
            async_add_entities(
                SmartControlFan(coordinator, address)
                for address in sorted(new_addresses)
            )
            known_addresses.update(new_addresses)

    async_add_new_zones()
    entry.async_on_unload(coordinator.async_add_listener(async_add_new_zones))


class SmartControlFan(SmartControlZoneEntity, FanEntity):
    """Expose a ventilation zone as a continuously adjustable fan."""

    _attr_name = None
    _attr_speed_count = 100
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | getattr(FanEntityFeature, "TURN_ON", 0)
        | getattr(FanEntityFeature, "TURN_OFF", 0)
    )

    def __init__(self, coordinator: SmartControlCoordinator, address: int) -> None:
        """Initialize a fan with a stable entity identifier."""
        super().__init__(coordinator, address)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_zone_{address}_fan"

    @property
    def is_on(self) -> bool | None:
        """Return whether the zone currently runs."""
        speed = self._zone.get("speed")
        return None if speed is None else speed > 0

    @property
    def percentage(self) -> int | None:
        """Convert the exact floating-point stage into a frontend percentage."""
        speed = self._zone.get("speed")
        return None if speed is None else stage_to_percentage(speed)

    @property
    def extra_state_attributes(self) -> dict[str, float] | None:
        """Expose the exact native stage without frontend percentage rounding."""
        speed = self._zone.get("speed")
        return None if speed is None else {"fan_stage": round(speed, 3)}

    async def async_set_percentage(self, percentage: int) -> None:
        """Set a zone's speed through Home Assistant's fan interface."""
        await self.coordinator.async_set_stage(
            self._address, percentage_to_stage(percentage)
        )

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn the zone on using its previous or requested speed."""
        del preset_mode, kwargs
        stage = (
            percentage_to_stage(percentage)
            if percentage is not None
            else self._zone.get("speed") or DEFAULT_STAGE
        )
        await self.coordinator.async_set_stage(self._address, stage)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the zone off by writing its zero stage."""
        del kwargs
        await self.coordinator.async_set_stage(self._address, 0.0)

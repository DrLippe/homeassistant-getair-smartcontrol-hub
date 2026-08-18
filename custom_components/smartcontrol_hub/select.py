"""Ventilation-mode selection for SmartControl ventilation zones."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, VENTILATION_MODES, VENTILATION_MODES_REVERSE
from .coordinator import SmartControlCoordinator
from .entity import SmartControlZoneEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up current and subsequently discovered ventilation modes."""
    coordinator: SmartControlCoordinator = hass.data[DOMAIN][entry.entry_id]
    known_addresses: set[int] = set()

    @callback
    def async_add_new_zones() -> None:
        new_addresses = set(coordinator.data["zones"]) - known_addresses
        if new_addresses:
            async_add_entities(
                SmartControlVentilationMode(coordinator, address)
                for address in sorted(new_addresses)
            )
            known_addresses.update(new_addresses)

    async_add_new_zones()
    entry.async_on_unload(coordinator.async_add_listener(async_add_new_zones))


class SmartControlVentilationMode(SmartControlZoneEntity, SelectEntity):
    """Select supply, exhaust, or alternating ventilation."""

    _attr_translation_key = "ventilation_mode"
    _attr_options = list(VENTILATION_MODES)

    def __init__(self, coordinator: SmartControlCoordinator, address: int) -> None:
        """Initialize the ventilation mode selector."""
        super().__init__(coordinator, address)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_zone_{address}_mode"

    @property
    def current_option(self) -> str | None:
        """Decode the ventilation mode from the property's low nibble."""
        raw_mode = self._zone.get("mode")
        return (
            VENTILATION_MODES_REVERSE.get(raw_mode & 0x0F)
            if raw_mode is not None
            else None
        )

    async def async_select_option(self, option: str) -> None:
        """Write a supported mode and reject invalid service calls."""
        if option not in VENTILATION_MODES:
            raise HomeAssistantError(f"Unsupported ventilation mode: {option}")
        await self.coordinator.async_set_mode(
            self._address, VENTILATION_MODES[option]
        )

"""Shared hub and ventilation-zone entity implementations."""

from __future__ import annotations

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, INTEGRATION_NAME, MANUFACTURER, MODEL
from .coordinator import SmartControlCoordinator
from .models import ZoneData


class SmartControlEntity(CoordinatorEntity[SmartControlCoordinator]):
    """Base entity belonging to the physical SmartControl Hub."""

    _attr_has_entity_name = True

    @property
    def device_info(self) -> DeviceInfo:
        """Return the parent hub device and its detected firmware."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.entry.entry_id)},
            name=INTEGRATION_NAME,
            manufacturer=MANUFACTURER,
            model=MODEL,
            sw_version=self.coordinator.data["system"].get("firmware"),
        )


class SmartControlZoneEntity(SmartControlEntity):
    """Base entity belonging to a ventilation zone below the hub device."""

    def __init__(self, coordinator: SmartControlCoordinator, address: int) -> None:
        """Associate the entity with its stable protocol object address."""
        super().__init__(coordinator)
        self._address = address

    @property
    def device_info(self) -> DeviceInfo:
        """Represent each configured zone as a separate linked device."""
        hub_identifier = self.coordinator.entry.entry_id
        return DeviceInfo(
            identifiers={(DOMAIN, f"{hub_identifier}_zone_{self._address}")},
            name=self._zone.get("name") or f"Zone {self._address}",
            manufacturer=MANUFACTURER,
            model="SmartControl ventilation zone",
            via_device=(DOMAIN, hub_identifier),
        )

    @property
    def _zone(self) -> ZoneData:
        """Return the current snapshot for this zone."""
        return self.coordinator.data["zones"].get(self._address, {})

    @property
    def available(self) -> bool:
        """Mark disappeared zones unavailable without removing their history."""
        return super().available and self._address in self.coordinator.data["zones"]

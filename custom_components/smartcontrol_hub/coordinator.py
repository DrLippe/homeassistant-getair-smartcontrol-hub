"""Coordinate polling and writes for a getAir SmartControl Hub."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import SmartControlError, SmartControlHub
from .const import DOMAIN, UPDATE_INTERVAL
from .models import HubData

_LOGGER = logging.getLogger(__name__)


class SmartControlCoordinator(DataUpdateCoordinator[HubData]):
    """Keep one local connection and distribute its snapshots to all entities."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, client: SmartControlHub
    ) -> None:
        """Initialize shared polling for a single configured hub."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.unique_id or entry.entry_id}",
            update_interval=UPDATE_INTERVAL,
        )
        self.entry = entry
        self.client = client

    async def _async_update_data(self) -> HubData:
        """Poll the blocking TCP client without blocking Home Assistant."""
        try:
            return await self.hass.async_add_executor_job(self.client.update)
        except (OSError, SmartControlError) as err:
            raise UpdateFailed(f"Unable to communicate with SmartControl Hub: {err}") from err

    async def async_set_stage(self, address: int, stage: float) -> None:
        """Write an exact floating-point fan stage to a ventilation zone."""
        await self._async_write(self.client.set_stage, address, stage)

    async def async_set_mode(self, address: int, mode: int) -> None:
        """Write a ventilation mode to a ventilation zone."""
        await self._async_write(self.client.set_mode, address, mode)

    async def async_set_target_temperature(
        self, address: int, temperature: float
    ) -> None:
        """Write the target temperature to a ventilation zone."""
        await self._async_write(self.client.set_target_temp, address, temperature)

    async def _async_write(self, method, address: int, value: int | float) -> None:
        """Translate connection failures into Home Assistant action errors."""
        try:
            await self.hass.async_add_executor_job(method, address, value)
        except (OSError, SmartControlError) as err:
            raise HomeAssistantError(
                f"Unable to send command to SmartControl Hub: {err}"
            ) from err
        await self.async_request_refresh()

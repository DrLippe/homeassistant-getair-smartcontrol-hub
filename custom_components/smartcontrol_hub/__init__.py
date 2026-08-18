"""Home Assistant integration for getAir SmartControl ventilation hubs."""

from __future__ import annotations

import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant

from .client import SmartControlHub
from .const import DEFAULT_PORT, DOMAIN
from .coordinator import SmartControlCoordinator

PLATFORMS: tuple[Platform, ...] = (
    Platform.FAN,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Connect to the hub and set up its Home Assistant platforms."""
    client = SmartControlHub(
        entry.data[CONF_HOST], entry.data.get(CONF_PORT, DEFAULT_PORT)
    )
    coordinator = SmartControlCoordinator(hass, entry, client)

    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        await hass.async_add_executor_job(client.close)
        raise

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    try:
        forward_setups = getattr(hass.config_entries, "async_forward_entry_setups", None)
        if forward_setups is not None:
            await forward_setups(entry, PLATFORMS)
        else:
            await asyncio.gather(
                *(
                    hass.config_entries.async_forward_entry_setup(entry, platform)
                    for platform in PLATFORMS
                )
            )
    except Exception:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        await hass.async_add_executor_job(client.close)
        raise

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload every platform and close the persistent hub connection."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False

    coordinator: SmartControlCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
    await hass.async_add_executor_job(coordinator.client.close)
    if not hass.data[DOMAIN]:
        hass.data.pop(DOMAIN)
    return True

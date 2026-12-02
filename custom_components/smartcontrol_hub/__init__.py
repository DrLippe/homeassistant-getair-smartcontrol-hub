"""Home Assistant integration for getAir SmartControl ventilation hubs."""

from __future__ import annotations

import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .client import SmartControlHub
from .const import DEFAULT_PORT, DOMAIN
from .coordinator import SmartControlCoordinator

def _migrate_zone_registry(hass: HomeAssistant, entry: ConfigEntry, zones: dict) -> None:
    """Preserve entity_ids by migrating old address-based registry entries.

    The stored device's original controller name, not its current address, is
    the authority. Ambiguous or unnamed legacy devices are left untouched.
    """
    devices = dr.async_get(hass)
    entities = er.async_get(hass)
    names = {key: key for key in zones}
    prefix = f"{entry.entry_id}_zone_"

    for device in list(devices.devices.values()):
        old = next(
            (ident for domain, ident in device.identifiers
             if domain == DOMAIN and ident.startswith(prefix)
             and ident[len(prefix):].isdigit()), None
        )
        if old is None:
            continue
        # The device registry retains its original reported name across
        # address changes; do not use name_by_user as an identity source.
        name = (device.name or "").strip().casefold()
        if name not in names:
            continue
        addr = old[len(prefix):]
        old_part = f"{prefix}{addr}_"
        new_part = f"{prefix}{name}_"
        matching = [
            entity for entity in list(entities.entities.values())
            if entity.config_entry_id == entry.entry_id
            and entity.device_id == device.id
            and entity.unique_id.startswith(old_part)
        ]
        if any(entities.async_get_entity_id(
            entity.domain, DOMAIN,
            new_part + entity.unique_id[len(old_part):]
        ) not in (None, entity.entity_id) for entity in matching):
            continue
        for entity in matching:
            entities.async_update_entity(
                entity.entity_id,
                new_unique_id=new_part + entity.unique_id[len(old_part):],
            )
        new_identifier = (DOMAIN, f"{prefix}{name}")
        if devices.async_get_device(identifiers={new_identifier}) not in (None, device):
            continue
        devices.async_update_device(
            device.id,
            new_identifiers=(device.identifiers - {(DOMAIN, old)})
                            | {new_identifier},
        )


PLATFORMS: tuple[Platform, ...] = (
    Platform.BUTTON,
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

    _migrate_zone_registry(hass, entry, coordinator.data["zones"])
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

"""Typed state snapshots returned by the SmartControl Hub client."""

from __future__ import annotations

from typing import TypedDict


class ZoneData(TypedDict):
    """Values associated with a single controllable ventilation zone."""

    name: str
    address: int
    speed: float | None
    mode: int | None
    target_temp: float | None
    humidity: float | None
    temperature: float | None
    zone_number: int | None
    run_hours: int | None
    filter_change_hours: int | None
    target_humidity: int | None
    use_voc: int | None
    silent_automatic: int | None
    time_profile: int | None
    deadline: int | None
    air_quality: float | None
    iaq_accuracy: int | None


class SystemData(TypedDict):
    """Values exposed by the SmartControl hub itself."""

    pressure: float | None
    air_quality: float | None
    iaq_accuracy: int | None
    run_hours: int | None
    firmware: str | None
    zone_count: int | None
    mode_lock: int | None
    notification: str | None


class HubData(TypedDict):
    """Complete data snapshot delivered to Home Assistant entities."""

    zones: dict[str, ZoneData]
    system: SystemData

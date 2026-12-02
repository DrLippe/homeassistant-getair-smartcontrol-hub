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


class SystemData(TypedDict):
    """Values exposed by the SmartControl hub itself."""

    pressure: float | None
    air_quality: float | None
    iaq_accuracy: int | None
    run_hours: int | None
    firmware: str | None


class HubData(TypedDict):
    """Complete data snapshot delivered to Home Assistant entities."""

    zones: dict[str, ZoneData]
    system: SystemData

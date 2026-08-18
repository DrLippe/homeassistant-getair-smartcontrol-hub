"""Configuration and reconfiguration flows for SmartControl hubs."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT

from .client import SmartControlError, SmartControlHub, discover
from .const import DEFAULT_PORT, DOMAIN, INTEGRATION_NAME


class SmartControlConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up and maintain a locally connected SmartControl Hub."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Discover the hub and verify connectivity before saving it."""
        errors: dict[str, str] = {}
        suggested_host = ""

        if user_input is None:
            discovered = await self.hass.async_add_executor_job(discover)
            if discovered is not None:
                suggested_host = discovered[0]
        else:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)

            try:
                await self._async_validate_connection(host, port)
            except (OSError, SmartControlError):
                errors["base"] = "cannot_connect"
                suggested_host = host
            else:
                await self.async_set_unique_id(host.casefold())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=INTEGRATION_NAME,
                    data={CONF_HOST: host, CONF_PORT: port},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self._schema(suggested_host),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Update the hub address after an IP address or port change."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="entry_not_found")

        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            try:
                await self._async_validate_connection(host, port)
            except (OSError, SmartControlError):
                errors["base"] = "cannot_connect"
            else:
                self.hass.config_entries.async_update_entry(
                    entry,
                    data={**entry.data, CONF_HOST: host, CONF_PORT: port},
                    unique_id=host.casefold(),
                )
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reconfigure_successful")

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self._schema(
                entry.data[CONF_HOST], entry.data.get(CONF_PORT, DEFAULT_PORT)
            ),
            errors=errors,
        )

    async def _async_validate_connection(self, host: str, port: int) -> None:
        """Open and always close a temporary validation connection."""
        client = SmartControlHub(host, port)
        try:
            await self.hass.async_add_executor_job(client.test_connection)
        finally:
            await self.hass.async_add_executor_job(client.close)

    @staticmethod
    def _schema(host: str, port: int = DEFAULT_PORT) -> vol.Schema:
        """Create the shared host and port configuration schema."""
        return vol.Schema(
            {
                vol.Required(CONF_HOST, default=host): str,
                vol.Optional(CONF_PORT, default=port): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=65535)
                ),
            }
        )

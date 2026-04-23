"""Config flow for Device Sets."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant

from .const import DOMAIN, CONF_API_URL, CONF_API_KEY


class DeviceSetsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for Device Sets."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            return self.async_create_entry(
                title="Device Sets",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Optional(CONF_API_URL, default=""): str,
                vol.Optional(CONF_API_KEY, default=""): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "api_url": "https://your-api.example.com",
            },
        )

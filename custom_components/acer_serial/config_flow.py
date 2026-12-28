"""Config flow for ACER-Serial."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import selector

from . import async_get_models
from .const import CONF_MODEL, CONF_POLL, CONF_PORT, DOMAIN
from .hub import ProjectorHub


class AcerSerialConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up or reconfigure a projector."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        """Initial setup."""
        return await self._async_step("user", user_input, {})

    async def async_step_reconfigure(self, user_input=None) -> ConfigFlowResult:
        """Change port, model or polling."""
        return await self._async_step(
            "reconfigure", user_input, dict(self._get_reconfigure_entry().data)
        )

    async def _async_step(self, step_id, user_input, current) -> ConfigFlowResult:
        models = await async_get_models(self.hass)
        errors = {}
        if user_input is not None:
            current = user_input
            port = user_input[CONF_PORT]
            own_id = self._get_reconfigure_entry().entry_id if step_id == "reconfigure" else None
            if any(
                e.data[CONF_PORT] == port and e.entry_id != own_id
                for e in self._async_current_entries()
            ):
                return self.async_abort(reason="already_configured")
            model = models[user_input[CONF_MODEL]]
            try:
                await ProjectorHub(port, model).async_test()
            except (OSError, TimeoutError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                if step_id == "reconfigure":
                    return self.async_update_reload_and_abort(
                        self._get_reconfigure_entry(), title=model.label, data=user_input
                    )
                return self.async_create_entry(title=model.label, data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_MODEL): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=key, label=m.label)
                            for key, m in models.items()
                        ]
                    )
                ),
                vol.Required(CONF_PORT): selector.SerialPortSelector(),
                vol.Required(CONF_POLL, default=False): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, current),
            errors=errors,
        )

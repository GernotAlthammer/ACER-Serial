"""ACER-Serial: control projectors over RS232."""

from __future__ import annotations

from pathlib import Path

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ConfigEntryError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import CONF_MODEL, CONF_PORT, DOMAIN, USER_MODEL_DIR
from .entity import async_send_checked
from .hub import ProjectorHub
from .models import load_models

PLATFORMS = [Platform.BUTTON, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

SEND_SCHEMA = vol.Schema(
    {vol.Required("config_entry_id"): cv.string, vol.Required("command"): cv.string}
)


async def async_get_models(hass: HomeAssistant):
    """Load all model definitions."""
    user_dir = Path(hass.config.path(USER_MODEL_DIR))
    return await hass.async_add_executor_job(load_models, user_dir)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the send_command action."""

    async def send_command(call: ServiceCall) -> ServiceResponse:
        entry = hass.config_entries.async_get_entry(call.data["config_entry_id"])
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError("Projector not found or not loaded")
        hub: ProjectorHub = entry.runtime_data
        command = hub.model.commands.get(call.data["command"])
        if command is None:
            raise ServiceValidationError(f"Unknown command: {call.data['command']}")
        reply = await async_send_checked(hub, command.code)
        return {"reply": reply} if call.return_response else None

    hass.services.async_register(
        DOMAIN, "send_command", send_command, SEND_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a projector. An unplugged adapter only fails the single command."""
    models = await async_get_models(hass)
    model = models.get(entry.data[CONF_MODEL])
    if model is None:
        raise ConfigEntryError(f"Model definition missing: {entry.data[CONF_MODEL]}")
    entry.runtime_data = ProjectorHub(entry.data[CONF_PORT], model)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a projector."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

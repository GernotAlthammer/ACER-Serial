"""Base entity."""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .hub import ProjectorHub


async def async_send_checked(hub: ProjectorHub, data: bytes) -> str:
    """Send and convert port errors into Home Assistant errors."""
    try:
        return await hub.async_send(data)
    except (OSError, TimeoutError) as err:
        raise HomeAssistantError(f"Serial error on {hub.port}: {err}") from err


class ProjectorEntity(Entity):
    """Entity belonging to a projector."""

    _attr_has_entity_name = True

    def __init__(self, entry, key: str) -> None:
        """Initialise."""
        self.hub: ProjectorHub = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer=self.hub.model.manufacturer,
            model=self.hub.model.name,
            name=entry.title,
        )

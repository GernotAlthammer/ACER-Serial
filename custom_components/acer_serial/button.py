"""One button per projector command."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity

from .entity import ProjectorEntity, async_send_checked

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    """Create the buttons from the model definition."""
    async_add_entities(
        CommandButton(entry, command)
        for command in entry.runtime_data.model.commands.values()
    )


class CommandButton(ProjectorEntity, ButtonEntity):
    """Send one command."""

    def __init__(self, entry, command) -> None:
        """Initialise."""
        super().__init__(entry, command.key)
        self.command = command
        self._attr_name = command.name
        self._attr_icon = command.icon

    async def async_press(self) -> None:
        """Send the command."""
        reply = await async_send_checked(self.hub, self.command.code)
        _LOGGER.debug("%s: reply %r", self.command.key, reply)

"""Power switch."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_ON
from homeassistant.helpers.restore_state import RestoreEntity

from .const import CONF_POLL
from .entity import ProjectorEntity, async_send_checked

SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    """Create the power switch if the model defines power commands."""
    model = entry.runtime_data.model
    if model.power_on and model.power_off:
        poll = entry.data.get(CONF_POLL, False) and model.state_query is not None
        async_add_entities([PowerSwitch(entry, poll)], update_before_add=poll)


class PowerSwitch(ProjectorEntity, SwitchEntity, RestoreEntity):
    """Projector power. State is assumed unless polling is enabled."""

    _attr_translation_key = "power"

    def __init__(self, entry, poll: bool) -> None:
        """Initialise."""
        super().__init__(entry, "power")
        self._attr_should_poll = poll
        self._attr_assumed_state = not poll

    async def async_added_to_hass(self) -> None:
        """Restore the last assumed state."""
        await super().async_added_to_hass()
        if not self.should_poll and (last := await self.async_get_last_state()):
            self._attr_is_on = last.state == STATE_ON

    async def async_turn_on(self, **kwargs) -> None:
        """Switch on."""
        await self._async_set(self.hub.model.power_on, True)

    async def async_turn_off(self, **kwargs) -> None:
        """Switch off."""
        await self._async_set(self.hub.model.power_off, False)

    async def _async_set(self, key: str, state: bool) -> None:
        await async_send_checked(self.hub, self.hub.model.commands[key].code)
        self._attr_is_on = state
        self.async_write_ha_state()

    async def async_update(self) -> None:
        """Query the lamp state; keep the last state if the reply is unclear."""
        query = self.hub.model.state_query
        try:
            reply = await self.hub.async_send(query.code)
        except (OSError, TimeoutError):
            self._attr_available = False
            return
        self._attr_available = True
        if query.on in reply:
            self._attr_is_on = True
        elif query.off in reply:
            self._attr_is_on = False

"""The child role: tell the hub which updates are pending here.

Report only. A child subscribes to nothing from the hub and installs nothing.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .const import CONF_UNIT, RESYNC_DEBOUNCE_SECONDS, RESYNC_INTERVAL_HOURS
from .updates import PendingUpdate, build_payload, pending_from_states, updates_topic

_LOGGER = logging.getLogger(__name__)


class UnityChild:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.unit: str = entry.data[CONF_UNIT]
        self.topic = updates_topic(self.unit)
        self.pending: list[PendingUpdate] = []
        self._sent: list[PendingUpdate] | None = None
        self._unsubs: list[CALLBACK_TYPE] = []
        self._debounce: CALLBACK_TYPE | None = None

    async def async_start(self) -> None:
        @callback
        def is_update(data) -> bool:
            return data["entity_id"].startswith("update.")

        self._unsubs.append(
            self.hass.bus.async_listen(EVENT_STATE_CHANGED, self._on_change, event_filter=is_update)
        )
        self._unsubs.append(mqtt.async_subscribe_connection_status(self.hass, self._on_mqtt_status))
        self._unsubs.append(
            async_track_time_interval(
                self.hass, self._on_interval, timedelta(hours=RESYNC_INTERVAL_HOURS)
            )
        )
        await self.async_report(force=True)
        # Update entities appear as their integrations finish loading.
        self._unsubs.append(async_at_started(self.hass, self._on_started))

    @callback
    def stop(self) -> None:
        if self._debounce:
            self._debounce()
            self._debounce = None
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    async def async_report(self, *, force: bool = False) -> None:
        self.pending = pending_from_states(
            (s.entity_id, s.state, s.attributes) for s in self.hass.states.async_all("update")
        )
        if not force and self.pending == self._sent:
            return
        self._sent = self.pending
        payload = build_payload(self.pending, dt_util.utcnow().isoformat(timespec="seconds"))
        await mqtt.async_publish(self.hass, self.topic, payload, qos=0, retain=True)

    @callback
    def _on_change(self, event: Event) -> None:
        if self._debounce:
            self._debounce()
        self._debounce = async_call_later(self.hass, RESYNC_DEBOUNCE_SECONDS, self._on_quiet)

    async def _on_quiet(self, _now: datetime) -> None:
        self._debounce = None
        await self.async_report()

    async def _on_interval(self, _now: datetime) -> None:
        await self.async_report(force=True)

    async def _on_started(self, _hass: HomeAssistant) -> None:
        await self.async_report()

    @callback
    def _on_mqtt_status(self, connected: bool) -> None:
        if connected:
            self.hass.async_create_task(self.async_report(force=True))


async def async_remove_child_data(hass: HomeAssistant, unit: str) -> None:
    """Leaving the child role clears the retained report."""
    if await mqtt.async_wait_for_mqtt_client(hass):
        await mqtt.async_publish(hass, updates_topic(unit), "", qos=0, retain=True)

"""Hub side: one "pending updates" sensor per child, from the child's report."""
from __future__ import annotations

from homeassistant.components import mqtt
from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_UNIT, DOMAIN, SUBENTRY_CHILD
from .topics import valid_unit
from .updates import Report, parse_payload, updates_topic


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    for subentry in entry.subentries.values():
        unit = subentry.data.get(CONF_UNIT, "")
        if subentry.subentry_type == SUBENTRY_CHILD and valid_unit(unit):
            async_add_entities(
                [ChildUpdatesSensor(entry.entry_id, unit)], config_subentry_id=subentry.subentry_id
            )


class ChildUpdatesSensor(SensorEntity):
    """Unknown until the child reports. An empty retained payload (the child
    left) makes it unknown again; anything malformed is ignored."""

    _attr_should_poll = False
    _attr_icon = "mdi:package-up"
    _unrecorded_attributes = frozenset({"updates"})

    def __init__(self, entry_id: str, unit: str) -> None:
        self._unit = unit
        self._report: Report | None = None
        self._attr_unique_id = f"{DOMAIN}_{entry_id}_{unit}_pending_updates"
        self._attr_name = f"Unity {unit} pending updates"

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            await mqtt.async_subscribe(self.hass, updates_topic(self._unit), self._on_report, qos=0)
        )

    @callback
    def _on_report(self, message) -> None:
        if message.payload == "":
            self._report = None
        else:
            report = parse_payload(message.payload)
            if report is None:
                return
            self._report = report
        self.async_write_ha_state()

    @property
    def native_value(self) -> int | None:
        return None if self._report is None else self._report.total_pending

    @property
    def extra_state_attributes(self) -> dict | None:
        if self._report is None:
            return None
        return {
            "reported_at": self._report.reported_at,
            "updates": [u.as_dict() for u in self._report.items],
        }

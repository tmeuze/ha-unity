"""Unity: grant selected entities to child Home Assistant instances over MQTT.

An instance is set up as a hub or as a child. The hub publishes, revokes and
takes commands. A child (optional: plain MQTT is enough to receive entities)
reports its pending updates to the hub. See docs/architecture.md.
"""
from __future__ import annotations

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .child import UnityChild, async_remove_child_data
from .const import (
    CONF_HUB_STATUS_TOPIC,
    CONF_ROLE,
    CONF_UNIT,
    DEFAULT_HUB_STATUS,
    ROLE_CHILD,
    ROLE_HUB,
)
from .manager import UnityHub, async_remove_hub_data

HUB_PLATFORMS = [Platform.SENSOR]

type UnityConfigEntry = ConfigEntry[UnityHub | UnityChild]


def _is_child(entry: ConfigEntry) -> bool:
    return entry.data.get(CONF_ROLE, ROLE_HUB) == ROLE_CHILD


async def async_setup_entry(hass: HomeAssistant, entry: UnityConfigEntry) -> bool:
    if not await mqtt.async_wait_for_mqtt_client(hass):
        raise ConfigEntryNotReady("The MQTT integration is not connected")
    if _is_child(entry):
        child = UnityChild(hass, entry)
        await child.async_start()
        entry.runtime_data = child
        entry.async_on_unload(child.stop)
        return True
    hub = UnityHub(hass, entry)
    await hub.async_start()
    entry.runtime_data = hub
    entry.async_on_unload(hub.async_stop)
    # Subentries (children) and options changes reload the entry.
    entry.async_on_unload(entry.add_update_listener(_reload))
    await hass.config_entries.async_forward_entry_setups(entry, HUB_PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: UnityConfigEntry) -> bool:
    if _is_child(entry):
        return True
    return await hass.config_entries.async_unload_platforms(entry, HUB_PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: UnityConfigEntry) -> None:
    """Deleting the entry clears what this instance published."""
    if _is_child(entry):
        await async_remove_child_data(hass, entry.data[CONF_UNIT])
        return
    await async_remove_hub_data(hass, entry.data.get(CONF_HUB_STATUS_TOPIC) or DEFAULT_HUB_STATUS)


async def _reload(hass: HomeAssistant, entry: UnityConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)

"""The child role end to end, and the hub's view of a child's report."""
import json
from datetime import timedelta

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_mqtt_message, async_fire_time_changed

from custom_components.unity.const import DOMAIN

from .conftest import make_entry, published

TOPIC = "alpha/unity/updates"


async def _child(hass: HomeAssistant, unit: str = "alpha"):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"next_step_id": "child"})
    return await hass.config_entries.flow.async_configure(result["flow_id"], {"unit": unit})


async def _quiet(hass: HomeAssistant) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=6))
    await hass.async_block_till_done()


async def test_child_reports_only_pending_updates(hass: HomeAssistant, mqtt_mock) -> None:
    hass.states.async_set("update.core", "on", {"title": "Core", "installed_version": "1", "latest_version": "2"})
    result = await _child(hass)
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY and result["data"]["role"] == "child"
    payload, retain = published(mqtt_mock)[TOPIC]
    assert retain and [i["entity_id"] for i in json.loads(payload)["items"]] == ["update.core"]
    # it publishes nothing else
    assert [t for t in published(mqtt_mock) if t.startswith("alpha/")] == [TOPIC]

    hass.states.async_set("update.core", "off")
    await _quiet(hass)
    assert json.loads(published(mqtt_mock)[TOPIC][0])["items"] == []


async def test_child_has_no_hub_controls_and_clears_up(hass: HomeAssistant, mqtt_mock) -> None:
    await _child(hass)
    await hass.async_block_till_done()
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert entry.supports_options is False
    assert entry.supported_subentry_types == {}
    await hass.config_entries.async_remove(entry.entry_id)
    assert published(mqtt_mock)[TOPIC] == ("", True)


async def test_child_unit_name_is_checked(hass: HomeAssistant, mqtt_mock) -> None:
    result = await _child(hass, "a/b")
    assert result["type"] is FlowResultType.FORM and result["errors"]["unit"] == "invalid_unit"


async def test_hub_shows_a_childs_report(hass: HomeAssistant, mqtt_mock, world) -> None:
    entry = make_entry(world)          # made without a role: an existing install
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    entity_id = reg.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}_{entry.entry_id}_alpha_pending_updates")
    assert hass.states.get(entity_id).state == "unknown"

    report = {"v": 1, "total": 1, "reported_at": "t", "items": [{"entity_id": "update.core", "name": "Core"}]}
    async_fire_mqtt_message(hass, TOPIC, json.dumps(report))
    await hass.async_block_till_done()
    state = hass.states.get(entity_id)
    assert state.state == "1" and state.attributes["updates"][0]["name"] == "Core"

    async_fire_mqtt_message(hass, TOPIC, "garbage")
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "1"

    async_fire_mqtt_message(hass, TOPIC, "")
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "unknown"

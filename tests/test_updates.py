"""The child's update report: building it and refusing to trust it."""
import json

from custom_components.unity import topics, updates


def test_only_pending_update_entities_are_reported():
    got = updates.pending_from_states([
        ("update.b", "on", {"title": "B", "installed_version": "1", "latest_version": "2"}),
        ("update.a", "on", {"friendly_name": "A"}),
        ("update.current", "off", {}),
        ("update.gone", "unavailable", {}),
        ("light.x", "on", {}),
    ])
    assert [(u.entity_id, u.name, u.latest) for u in got] == [("update.a", "A", ""), ("update.b", "B", "2")]


def test_round_trip_and_limits():
    pending = updates.pending_from_states(
        (f"update.x{i:04}", "on", {"title": "t" * 500}) for i in range(500)
    )
    payload = updates.build_payload(pending, "2026-01-01T00:00:00+00:00")
    assert len(payload.encode()) <= updates.MAX_PAYLOAD_BYTES
    report = updates.parse_payload(payload)
    assert report.total_pending == 500 and len(report.items) <= updates.MAX_ITEMS
    assert len(report.items[0].name) == updates.MAX_TEXT


def test_untrusted_reports_are_refused():
    good = {"v": 1, "items": [{"entity_id": "update.a"}]}
    assert updates.parse_payload(json.dumps(good)).total_pending == 1
    for bad in [
        "", "nope", "[]", "{}", json.dumps({**good, "v": 2}), json.dumps({**good, "items": {}}),
        json.dumps({**good, "items": ["x"]}), json.dumps({**good, "items": [{"entity_id": "light.a"}]}),
        "[" * 100_000, " " * (updates.MAX_PAYLOAD_BYTES + 1), None,
    ]:
        assert updates.parse_payload(bad) is None, repr(bad)[:60]


def test_a_total_cannot_be_less_than_the_items_or_silly():
    items = [{"entity_id": "update.a"}]
    for total, want in [(0, 1), (True, 1), ("9", 1), (7, 7), (10**12, 100_000)]:
        assert updates.parse_payload(json.dumps({"v": 1, "total": total, "items": items})).total_pending == want


def test_the_report_topic_is_never_a_command():
    assert topics.parse_command_topic(updates.updates_topic("alpha"), "alpha") is None

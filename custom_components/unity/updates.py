"""The update report a child sends its hub. Pure; no Home Assistant imports.

The child publishes the updates that are pending on it, retained, to
``<unit>/unity/updates``. The hub only ever reads it. Nothing in a report can
make the hub act, and the hub treats every field as untrusted.
"""
from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

REPORT_VERSION = 1
MAX_ITEMS = 100
MAX_TEXT = 128
MAX_PAYLOAD_BYTES = 64 * 1024


def updates_topic(unit: str) -> str:
    """``<unit>/unity/updates``. Three levels, so it is never read as a command."""
    return f"{unit}/unity/updates"


def _text(value: Any) -> str:
    return value[:MAX_TEXT] if isinstance(value, str) else ""


@dataclass(frozen=True, slots=True)
class PendingUpdate:
    entity_id: str
    name: str
    installed: str
    latest: str

    def as_dict(self) -> dict[str, str]:
        return {
            "entity_id": self.entity_id,
            "name": self.name,
            "installed": self.installed,
            "latest": self.latest,
        }


@dataclass(frozen=True, slots=True)
class Report:
    items: tuple[PendingUpdate, ...]
    total_pending: int
    reported_at: str = ""


def pending_from_states(states: Iterable[tuple[str, str, Mapping[str, Any]]]) -> list[PendingUpdate]:
    """Pending updates from ``(entity_id, state, attributes)`` triples. An
    ``update`` entity is pending when it is ``on``; skipped and current ones are
    ``off``."""
    out = []
    for entity_id, state, attrs in states:
        if not entity_id.startswith("update.") or state != "on":
            continue
        out.append(
            PendingUpdate(
                entity_id=_text(entity_id),
                name=_text(attrs.get("title") or attrs.get("friendly_name") or entity_id),
                installed=_text(attrs.get("installed_version")),
                latest=_text(attrs.get("latest_version")),
            )
        )
    return sorted(out, key=lambda u: u.entity_id)


def build_payload(pending: list[PendingUpdate], reported_at: str) -> str:
    """Compact JSON, never larger than the hub accepts."""
    items = [u.as_dict() for u in pending[:MAX_ITEMS]]
    while True:
        payload = json.dumps(
            {"v": REPORT_VERSION, "reported_at": reported_at, "total": len(pending), "items": items},
            separators=(",", ":"),
        )
        if len(payload.encode()) <= MAX_PAYLOAD_BYTES or not items:
            return payload
        items = items[: len(items) * 3 // 4]


def parse_payload(payload: Any) -> Report | None:
    """A child's report, or None if it is not one. Fail closed: wrong types,
    wrong version and oversized payloads are rejected, long strings are cut."""
    if not isinstance(payload, str) or len(payload.encode(errors="replace")) > MAX_PAYLOAD_BYTES:
        return None
    try:
        data = json.loads(payload)
    except (ValueError, RecursionError):
        return None
    if not isinstance(data, dict) or data.get("v") != REPORT_VERSION:
        return None
    raw = data.get("items")
    if not isinstance(raw, list):
        return None
    items = []
    for entry in raw[:MAX_ITEMS]:
        if not isinstance(entry, dict):
            return None
        entity_id = _text(entry.get("entity_id"))
        if not entity_id.startswith("update."):
            return None
        items.append(
            PendingUpdate(
                entity_id=entity_id,
                name=_text(entry.get("name")),
                installed=_text(entry.get("installed")),
                latest=_text(entry.get("latest")),
            )
        )
    total = data.get("total")
    if not isinstance(total, int) or isinstance(total, bool) or total < len(items):
        total = len(items)
    return Report(tuple(items), min(total, 100_000), _text(data.get("reported_at")))

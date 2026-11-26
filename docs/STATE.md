# Where this got to

Last updated 2026-11-24, at version 0.3.0.

## What works

Unity 0.3.0 is released and installed on the author's hub. The hub role is
built: a hub config entry, one subentry per child, discovery, state,
availability, validated commands, persisted revocation, diagnostics and
thermostats. The earlier blueprints are gone and the integration is the only
implementation.

Verified on a real hub with two real children behind an EMQX broker:

- Discovery, state and availability, including common-floor entities reaching
  both children.
- Light colour, colour temperature, xy, effects and brightness, and fan
  percentage, preset, oscillation and on/off. These were checked in the
  blueprint version that the adapters were ported from.
- Negative tests: another child's entity is ignored by the hub, and a
  cross-topic publish is denied by the broker ACL.
- Integration 0.2 on Home Assistant 2026.11.0: counts matched exactly (three
  topics per entity, one marker), a no-op command from a child produced exactly
  one service call, and a command for another child's entity produced none.
- The 0.3.0 install shows the new **Add thermostat** option in the UI.

## What hasn't run on a real system

- Thermostats: the child card, the setpoint round trip, and the `none` preset
  release on RoomMind.
- Scenes and covers. The test hub has none.
- Recovery after an unclean MQTT disconnect (will message, then re-announce on
  reconnect). Tests cover it with a mocked client, but nobody has kicked the
  hub's MQTT client in the broker yet.

## Open items, in the suggested order

1. Run a thermostat live on one room (see [testing](testing.md)), then move it
   out of the list above.
2. Kick the hub's MQTT client in the broker and confirm `offline` then
   `online`.
3. Dashboards, and the HACS resources they need, pushed to children. PropSense
   will provide the dashboard mechanism, and Unity decides what each child gets.
   See [architecture](architecture.md).
4. A child-side component with last-known-good fallback.
5. Known gaps: light transitions, cover tilt, a per-child command quota (there
   is only a concurrency cap), and the sensors chosen for a thermostat, which
   are published as plain temperatures and are not checked against the policy.

## Known problems outside Unity

Commands to Zigbee lights can take seconds. Measurement on the author's setup
put Unity's share at 7 to 60 ms inbound and about 1 ms outbound, so the delay is
in Zigbee2MQTT and the radio, not in Unity.

The older, longer handoff notes for whoever picks up the code are in
[HANDOFF.md](../HANDOFF.md).

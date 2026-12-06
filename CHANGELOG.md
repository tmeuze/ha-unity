# Changelog

What changed in Unity and why. Unity uses semantic versions (`0.MINOR.PATCH`
while it is young), and the version in `manifest.json` matches the release tag.

The 0.3.0 and 0.2.0 sections were reconstructed from git history and the
earlier changelog on 2026-12-05. Their entries link commits because those
changes did not go through pull requests.

## Unreleased

- **Docs**: Reordered the README to the shared project layout, with a status
  block, an overview diagram and a settings table, and added state, decisions
  and ownership documents, so a newcomer can find what works and who controls
  what. ([`6267e9d`](https://github.com/tmeuze/ha-unity/commit/6267e9d))
- **Changed**: Two config form texts read more plainly: the child's label field
  is now "Child label", and the thermostat entity help no longer says guests
  "effectively set" it. ([`6267e9d`](https://github.com/tmeuze/ha-unity/commit/6267e9d))
- **Added**: A Dependabot cooldown, so new releases of Actions and test tools
  wait at least 7 days before they are proposed. ([`6267e9d`](https://github.com/tmeuze/ha-unity/commit/6267e9d))

## 0.3.0 - 2026-11-06 (reconstructed from git history)

### Breaking changes

- **Removed (breaking)**: The blueprints, their legacy tests, the import link
  script and the heartbeat example are gone, because the integration replaces
  all of them, including climate. If you still run blueprint automations, move
  to the integration using [the migration notes](docs/migration.md) before you
  delete your copies. ([`6ad4886`](https://github.com/tmeuze/ha-unity/commit/6ad4886))

**What you need to do:** nothing, unless you still depend on the blueprints.

### Changes

- **Added**: Thermostats. One hub climate entity (RoomMind works out of the box)
  can be granted to one child. The guest sees the current temperature, target
  and action and can change only the target, clamped to your range and the
  entity's own. This replaces the climate blueprint. Not run on a real system
  at release. ([`4e83d31`](https://github.com/tmeuze/ha-unity/commit/4e83d31))
- **Added**: An optional release of a guest's override: after a set number of
  minutes the hub selects the `none` preset, which returns RoomMind to its
  schedule. The deadline is saved, so a restart neither forgets nor extends it.
  ([`4e83d31`](https://github.com/tmeuze/ha-unity/commit/4e83d31))
- **Fixed**: An area prefix regex entered without its trailing space left a
  leading space in the child's suggested area. The result is now trimmed, and
  the field help shows the example in code formatting. This was numbered 0.2.1
  in the manifest but never released on its own. ([`ac59120`](https://github.com/tmeuze/ha-unity/commit/ac59120))
- **Fixed**: The thermostat help text used angle brackets, which Home
  Assistant's validation rejects as HTML. ([`a84747d`](https://github.com/tmeuze/ha-unity/commit/a84747d))
- **Docs**: Rewrote the guides for the integration and ported the broker ACL
  test to the new topics. ([`6ad4886`](https://github.com/tmeuze/ha-unity/commit/6ad4886))

## 0.2.0 - 2026-11-05 (reconstructed from git history)

The first release. It also includes the blueprint work numbered 0.1.0, which
was never released.

### Changes

- **Added**: Unity as a HACS integration. A hub entry with one subentry per
  child replaces the discovery, state, command bridge and heartbeat
  automations, so users set it up in the UI and write no automations.
  ([`38db535`](https://github.com/tmeuze/ha-unity/commit/38db535), [`0671bb0`](https://github.com/tmeuze/ha-unity/commit/0671bb0), [`10ee7ad`](https://github.com/tmeuze/ha-unity/commit/10ee7ad))
- **Added**: Revocation that survives restarts. Stale retained topics are
  cleared, the hub marker is announced again on every MQTT reconnect, retained
  commands are never executed, and diagnostics show what each child may see.
  ([`0671bb0`](https://github.com/tmeuze/ha-unity/commit/0671bb0))
- **Added**: The original blueprints for publishing discovery and state and
  bridging commands, driven by a whitelist of labels and floors. ([`53e1077`](https://github.com/tmeuze/ha-unity/commit/53e1077))
- **Added**: Blueprint support for climate target and mode sensors, temperature
  units and override expiry. ([`95316d4`](https://github.com/tmeuze/ha-unity/commit/95316d4))
- **Added**: Fans, scenes, covers and light effects. Garage, gate and door covers
  are blocked by default. ([`dd2a46b`](https://github.com/tmeuze/ha-unity/commit/dd2a46b))
- **Fixed**: Colour-capable lights that were off were advertised as on and off
  only. Colour temperature and colour are now carried. ([`4426102`](https://github.com/tmeuze/ha-unity/commit/4426102))
- **Fixed**: The example heartbeat also runs on the MQTT birth message, so the
  `online` marker comes back after the broker publishes the will.
  ([`c8b82a7`](https://github.com/tmeuze/ha-unity/commit/c8b82a7))
- **Fixed**: A device renamed on the hub keeps that name on the child, where the
  integration's default name was used before. ([`9f74c4d`](https://github.com/tmeuze/ha-unity/commit/9f74c4d))
- **Changed**: The project was renamed from PropSense to Unity (`ha-unity`),
  including the default hub status topic, now `ha-unity/hub/status`. The reason
  was not recorded in the commit. ([`f2a47b6`](https://github.com/tmeuze/ha-unity/commit/f2a47b6), [`66c052b`](https://github.com/tmeuze/ha-unity/commit/66c052b))
- **Docs**: Recorded exactly what had been verified on a real hub, and wrote the
  architecture design and migration guide.
  ([`d123417`](https://github.com/tmeuze/ha-unity/commit/d123417), [`23d4c5b`](https://github.com/tmeuze/ha-unity/commit/23d4c5b), [`6824921`](https://github.com/tmeuze/ha-unity/commit/6824921), [`fbd0781`](https://github.com/tmeuze/ha-unity/commit/fbd0781), [`2188a44`](https://github.com/tmeuze/ha-unity/commit/2188a44))
- **Added**: Brand icons and automated checks (hassfest, HACS validation and
  tests), which HACS needs. ([`6489ede`](https://github.com/tmeuze/ha-unity/commit/6489ede), [`2188a44`](https://github.com/tmeuze/ha-unity/commit/2188a44))

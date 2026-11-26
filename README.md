# Unity

**Unity grants selected Home Assistant entities from one hub to other Home Assistant instances (children), using the labels, floors and areas you already manage on the hub.**

> **Status: in testing.** Lights, switches, sensors, fans and the hub status
> marker have run live on a hub with two children, including a negative test
> across children. Light colour, colour temperature, xy, effects and fan
> controls were verified in the earlier blueprint form that this code was
> ported from. Over 230 automated tests cover the rest. Thermostats, scenes,
> covers and recovery after an unclean MQTT disconnect have not run on a real
> system yet. Read the [security model](docs/security-model.md) before exposing
> anything that matters.
> This project comes with no warranty or guarantee of fitness for any
> purpose. Use it at your own risk.
>
> **LLM use.** Built and maintained with substantial AI assistance (Claude
> Code). The owner sets the design and decides what ships. Commits that an
> assistant wrote carry a `Co-Authored-By` trailer.

<!-- Shown outside GitHub (HACS)? Absolute URL, so it also renders there.
     It only resolves once the file is on main. -->
<p align="center">
  <img src="https://raw.githubusercontent.com/tmeuze/ha-unity/main/docs/images/overview.svg" alt="Three layers: the hub holds the rules, an MQTT broker carries state down and commands up, and each child sees only its own entities." width="860">
</p>

## What it does

Unity is a HACS integration that you install on the hub only. You tell it which
children exist and which label and floors belong to each one. From then on it
publishes the matching entities to each child over MQTT discovery, keeps their
state current, and takes validated commands back. You create no automations, and
a child needs nothing but its normal MQTT integration.

An entity reaches a child only if it has that child's label and sits in an area
on one of the child's floors, or has the common label and sits on a common
floor. Anything else exposes nothing. When an entity stops qualifying, is
deleted, or its child is removed, Unity clears what it published.

## Use cases

**Reach for it when** you run several guest-facing Home Assistant instances
that must each see and control only their own devices, while everything
privileged (radios, locks, cloud accounts) stays on one hub. It also fits giving
a guest a thermostat in their room without letting them touch the schedule,
the modes or any other room.

**Look elsewhere when** you need locks, alarm panels, cameras or scripts shared
(they are excluded on purpose), or when one instance is all you have. For rules
and tagging on a single instance, see PropSense below.

## Getting started

You need Home Assistant 2026.9 or newer on the hub, the MQTT integration set up
there, one broker that all instances use, and a broker user for each instance
(see [the ACL example](docs/emqx-acl-example.conf)).

1. In HACS, open the menu, choose **Custom repositories**, and add
   `https://github.com/tmeuze/ha-unity` as an **Integration**. Download
   **Unity** and restart Home Assistant. Install it on the hub only.
2. Go to **Settings, Devices & services, Add integration, Unity.** Set the
   common label and floors if you want them, the hub status topic, the optional
   area prefix regex, and the cover classes to block.
3. Choose **Add child instance** (top right of the Unity page) once per child.
   Give it a unit name in lowercase, a label and its floors. The unit name
   becomes the first level of that child's MQTT topics, so it has to match what
   the child and the broker use.
4. On each child, set up MQTT with discovery prefix `<unit>/ha` and birth and
   will messages on `<unit>/status`. On the hub, set the MQTT will message to
   `offline` on the hub status topic, with retain on.
5. Label a test light on the hub and put it in an area on the child's floor. It
   should appear on the child.
6. Optional: choose **Add thermostat** on the Unity page. Pick the child, the
   hub climate entity (for RoomMind, the room entity `climate.roommind_<room>`),
   the range, and whether to end the override after some minutes. The climate
   entity needs the child's label and an area on its floor, like anything else.

Coming from the blueprints? See [the migration notes](docs/migration.md).

## Usage

Day to day you work in Home Assistant, not in Unity. Label an entity, put it in
an area on a child's floor, and it appears on that child within a few seconds.
Remove the label or move the area and it disappears. To give a guest a
thermostat, choose **Add thermostat** on the Unity page. The guest sees the
current temperature, the target and what the system is doing, and can change
only the target. An optional timer ends the override afterwards.

## Configuration

| Setting | What it does | Default |
|---|---|---|
| Common label and floors | Entities with this label reach every child, if they sit on a common floor. Set both or neither. | Off |
| Hub status topic | A retained topic that reads `online` while the hub is up. | `ha-unity/hub/status` |
| Area prefix to strip | An optional regex for a prefix on hub area names that must not reach a child, such as `^L[0-9]+ `. | Empty |
| Blocked cover classes | Covers of these classes are never shown to a child. | garage, gate, door |
| Child: unit name, label, floors | Who the child is, and what it may see. The unit name is the first level of its MQTT topics. | None |
| Thermostat: child, climate entity, range | Which room, which hub entity, and the lowest and highest target a guest can set. | None |

Unity owns the published topics and its own settings. You own the labels,
floors and areas, the broker users and the children's own settings. See
[ownership](docs/ownership.md) for the full list.

## How it works

The hub holds the rules. Unity reads your labels, floors and areas, decides what
each child may see, and publishes only that, retained, under the child's own
topic prefix. A child publishes a command back. For every command the hub checks
the whitelist again against live data and calls a hardcoded service. The entity
comes from the topic, not the payload, values are clamped, features must be
advertised, and retained commands are never executed. Unity also keeps the hub
status marker `online` and announces it again every time MQTT reconnects, so a
broker will message can't leave the children stuck unavailable. Each entity
carries a suggested area, so the child puts it in the matching room, and a device
you renamed on the hub keeps its name. [How it works](docs/how-it-works.md) has
the topics and a command step by step.

**PropSense is optional.** [PropSense](https://github.com/tmeuze/ha-propsense)
is a separate project: a rule engine for tagging and automating entities on a
single instance. Unity doesn't depend on it. It selects entities from Home
Assistant's own labels, floors and areas, and labels set by PropSense are
ordinary labels. Dashboard sync, which would use PropSense on the hub and the
children, is planned and not built. The [architecture notes](docs/architecture.md)
cover how the two projects relate.

**Limits.**

- Lights (colour, colour temperature, xy, effects), switches, sensors, binary
  sensors, fans, scenes, covers and thermostats. No locks, alarm panels, cameras
  or scripts, on purpose. Media players have no MQTT equivalent.
- Lights carry on and off, brightness, colour temperature, colour and effects,
  but not transitions or white-channel control. Covers carry open, close, stop
  and position, but not tilt.
- A scene shows up as a button, and its contents are the privilege. Activating
  it can change any entity the scene touches, including devices that belong to
  other children, and Unity can't check that. Label only scenes that are safe
  for that child.
- Covers of the classes garage, gate and door are blocked by default, and a
  cover whose state is unavailable is never exposed.
- A thermostat gives the guest a target and nothing else, in the hub's
  temperature unit.
- Command handling has a concurrency cap of 10, not a per-child quota.

## Documentation

| Read | For |
|---|---|
| [Where this got to](docs/STATE.md) | What is verified, what isn't, and the open items. Read first if you are picking this up. |
| [How it works](docs/how-it-works.md) | What is published when, the topics, a command step by step. |
| [Security model](docs/security-model.md) | The guarantees and what you must still do. |
| [Ownership](docs/ownership.md) | Who controls each thing Unity manages, and how it is backed up. |
| [Architecture](docs/architecture.md) | The design and the phases still to come. |
| [Decisions](docs/decisions.md) | The choices made so far, with reasons and costs. |
| [Testing](docs/testing.md) | The offline suite and a checklist for a real hub. |
| [Migrating from the blueprints](docs/migration.md) | Moving an older install over. |
| [Releasing](RELEASING.md) | How a release is cut. |

## Development

```bash
pyenv virtualenv 3.14.9 ha-unity && pyenv local ha-unity
pip install -r requirements-test.txt
python -m pytest -q
```

`policy.py`, `adapters.py`, `climate.py` and `topics.py` are pure Python with no
Home Assistant imports. `snapshot.py`, `manager.py` and `climate_runtime.py` are
the glue.

## Licence

MIT. See [LICENSE](LICENSE).

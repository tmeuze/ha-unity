# Decisions

Each entry says what was chosen, what it costs, and what would make us revisit
it. Entries are only appended, so reversals stay in the record.

## 1. A whitelist with strict label and floor pairs

An entity is exposed only if it has a child's label and sits in an area on one
of that child's floors, or has the common label and sits on a common floor. A
child label on a common floor, or the common label on a child floor, exposes
nothing. There is one implementation, in `policy.py`.

Cost: setting up a child takes a label and floors, not just a label. Revisit if
the pairing causes more mistakes than it prevents.

## 2. The domain list is hardcoded

Lights, switches, sensors, binary sensors, fans, scenes and covers are exposed.
The list is not configuration, except for the blocked cover classes. Locks,
alarm panels, cameras and scripts are excluded on purpose, and media players
have no MQTT platform at all.

## 3. Commands are validated on the hub every time

The entity comes from the topic and never from the payload. Services are
hardcoded per domain, values are clamped, features are checked against the
entity's current attributes, the policy is re-read from live registries for
each command, and retained commands are never executed.

Cost: every command does a registry read. Revisit if that shows up as latency;
the measured hop today is a few milliseconds.

## 4. The integration owns all MQTT (2026-11-05)

Users set up a hub and children in the UI and write no automations. Entities
use standard MQTT discovery, so a child works with no Unity component, and no
component on the hub holds a credential for a child.

Rejected: `mqtt_statestream` and `eventstream` (one base topic and no validated
command path), `remote_homeassistant` (a broad credential on the hub), and
renaming devices for access control, because names carry no policy and area and
label do.

## 5. Thermostats are an explicit grant, not an exposed domain

One hub climate entity goes to one child as a config subentry. The guest changes
only the target. Releasing the override is a fixed choice between `none` and
`preset_none`, not a free-form action. RoomMind's room entity provides everything
needed, and its `_override` entity is deprecated upstream.

## 6. PropSense is optional, not a dependency (2026-11-24)

PropSense is a separate project for single instances. Unity works without it and
describes only what it does today. When dashboard sync arrives, PropSense will
provide the mechanism (a rule action and a strategy that renders from rules) and
Unity decides which rules and dashboards each child gets and pushes them. This
replaces the earlier lean toward making PropSense Unity's engine.

## 7. Unity does not create user accounts (November 2026)

Audiences for dashboards come from accounts the owner already made. PropSense
takes user ids as plain input, and Unity won't provision users through the auth
API. Unity does push dashboards and the rules, resources and HACS components
they need to children.

Cost: the owner makes the guest and kiosk accounts by hand on each child.

## 8. Dashboards are presentation, not access control

A dashboard hides things from a view. A non-admin on a trusted subnet can still
read every entity state over the API, so the docs call these audiences. Only
Assist and voice exposure is enforced.

## 9. Unity has no interface of its own, so conformIT's accessibility options don't apply (2026-11-24)

Everything a person sees is a Home Assistant config form, built from labels and
descriptions in `strings.json`. Text size, high contrast, reduced motion, colour
scheme, keyboard use, focus rings and touch targets are Home Assistant's to
provide, and Unity adds nothing that changes them. Unity does follow the
[UI copy rules](https://github.com/almadon/conformIT/blob/main/docs/ui-copy.md):
plain labels, and errors that say what to do next.

Offered: none of the accessibility options, because there is no Unity screen to
put them on. Tested: nothing. The config forms have not been opened at 320, 390,
768 or 1280 px, at the largest text size, at 200% zoom or with a screen reader.
That is VERIFY, and it would be Home Assistant's rendering being tested, not
Unity's. If Unity ever ships its own panel or dashboard, it takes on the full set
and the viewport tests first.

## 10. Wait before taking new dependency releases (2026-11-24)

`.github/dependabot.yml` has a cooldown of 7 days for GitHub Actions and pip, and
14 days for major versions of pip packages. The GitHub Actions entry has no
`semver-major-days` because conformIT reports that Dependabot's support table
doesn't offer semver keys for that ecosystem, and others report that Dependabot
then rejects the whole file, which would stop every update without notice (VERIFY,
not reproduced). So a major version of an action waits only 7 days. After the file
is on GitHub, check Insights, Dependency graph, Dependabot for a config error. Dependabot doesn't apply the cooldown to security
updates, so those still arrive at once, but only if Dependabot security updates
are switched on in the repository settings, which no file can show and which I
haven't checked.

What this can't do: it does not look at how old a package really is, it does not
cover the HACS and hassfest actions that the workflow pulls from `@master` and
`@main` (a branch has no release to wait for), and `requirements-test.txt` only
holds the test tools, since the integration itself has no dependencies to pin.
Cost: slower access to fixes that aren't flagged as security fixes.

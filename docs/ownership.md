# Ownership

For each thing Unity manages: who controls it, how it is kept in sync, and where
you should make a change. Sync here is automatic, and the hub wins: edits to
what Unity published on a child are overwritten the next time the hub publishes.

| Thing | Owner | Mechanism | Why | Where to change it | Backup |
|---|---|---|---|---|---|
| Labels, floors, areas on the hub | You, in Home Assistant | Read only by Unity | They are the policy input and already live in the hub UI | The hub's Settings, Areas, labels and zones | Home Assistant backup |
| Unity hub settings, children, thermostats | Unity's config entry | Edited in the Unity UI, applied at once | One place defines who sees what | Settings, Devices & services, Unity | Home Assistant backup |
| Discovery, state and availability topics | Unity | Published retained and cleared when an entity stops qualifying, rewritten on change and every 6 hours | Children need a consistent copy, and revoked entities must disappear | Change the label, area or floor on the hub | Not backed up. Rebuilt from the hub; Unity remembers what it published so it can clear it |
| Hub status marker | Unity | Re-announced on every MQTT reconnect | A will message alone can leave children stuck unavailable | The marker topic in Unity's hub settings | Not needed |
| Thermostat deadlines | Unity | Saved, and an overdue release runs at startup | An override must still end after a restart | The thermostat's release setting | Home Assistant backup VERIFY exact storage location |
| The hub climate entity's target and preset | The thermostat controller (for example RoomMind) | Unity sets the target on a guest command and selects the `none` preset on release | Unity borrows control and doesn't replace the controller | The controller's own UI | The controller's own backup |
| MQTT broker users and the ACL | You, on the broker | Not touched by Unity | Broker rules are what stop a child from publishing outside its own topics | The broker ([example ACL](emqx-acl-example.conf)) | Broker backup |
| Each child's MQTT integration and accounts | You, on the child | Not touched by Unity | A child needs nothing from Unity but standard MQTT | The child's own settings | The child's own backup |

A command that arrives from a child is a request, not an edit of any of the
rows above. The hub decides each one against the live policy.

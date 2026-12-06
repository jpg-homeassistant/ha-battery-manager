# Battery queries and automation authorization

Device Battery Manager exposes the current inventory through the native
`device_battery_manager.get_batteries` action. It is a response-only action.
From Developer Tools, call it as an authenticated user to inspect the data
that user is allowed to read.

```yaml
action: device_battery_manager.get_batteries
data:
  status: attention
```

A script that runs with the invoking user's context can use:

```yaml
sequence:
  - action: device_battery_manager.get_batteries
    data:
      status: attention
    response_variable: dbm
  - if:
      - condition: template
        value_template: "{{ dbm.attention_required }}"
    then:
      - action: persistent_notification.create
        data:
          notification_id: device_battery_manager_attention
          title: Battery attention
          message: |-
            {% for battery in dbm.batteries + dbm.pending %}
              {{ battery.name or battery.id }}{% if battery.area %} ({{ battery.area }}){% endif %}
              {% if battery.percentage is not none %} — {{ battery.percentage }}%{% endif %}
            {% endfor %}
```

The optional stable `area` ID is combined with the status filter. The default
status is `all`. Use `attention` for `low` and `critical` together. The
individual selectors also accept `normal`, `unknown`, and `unavailable`.
Loss of availability is not a low-battery incident. The `count` field counts
confirmed physical sets. `pending_count` counts authorized unconfirmed readings
separately. Either collection can set `attention_required` after filtering.
The arrays contain display and original names, area, stable IDs and readings
as applicable. Physical sets also report availability separately from status.
Percent, type and quantity can be null. The response has no panel preferences
or pagination. Use area with the effective name. Where duplicate names also
share an area, use the original name or authorized source as a reference.

## Trust boundary

The action requires an active Home Assistant user in the service call's
context, with read permission on the relevant entities. It returns an
authorization error when that identity is absent. An unloaded integration
returns an explicit availability error to authenticated users. An empty
successful result means the authorized, filtered collection is empty.

Home Assistant Core 2026.12.0
[`AutomationEntity.async_trigger`](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/automation/entity.py)
creates `Context(parent_id=...)` without copying `user_id`. The public
[`TriggerInfo`](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/helpers/trigger/__init__.py)
contains the domain, name, variables and trigger metadata, with no authorized
principal. Core's admin service helper allows calls without a user ID, so
wrapping this lookup in that helper would not establish a read scope.
A global event with only a severity or a count can reveal when restricted
devices change, even without names.

A principal and revocation model for unattended access must be approved
before exposing a trigger or enabling unattended queries. The proposed
Blueprints (immediate, daily and helper synchronization) depend on that
decision. The desired immediate path distinguishes onset/escalation from
resolution, supports a quiet window across midnight, and rechecks the current
inventory. The daily path queries at its configured time, allowing overnight
incidents to surface in the morning. Helper reconciliation would run on
relevant transitions, startup and reload. A failed query must preserve the
helper's last state. No global DBM attention event is emitted.

A future optional helper or template binary sensor could provide a generic
attention signal for compatible external systems. A helper already on does
not transition again when another battery becomes low. Dynamic names and
levels require a notification channel that accepts dynamic text. Matter Hub
and Alexa capabilities must be verified for the specific deployment.

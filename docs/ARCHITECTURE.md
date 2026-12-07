# Architecture

This document describes the implemented architecture first, followed by approved future scope and conditional design guidance. See [Status](STATUS.md) for evidence and acceptance limits. Requirements remain in [Specification](SPECIFICATION.md).

## Implemented architecture and lifecycle contracts

- **Lifecycle.** Use a single local Config Flow and a typed config entry. Register namespaced WebSocket commands and static routes for compiled public assets once per HA process in `async_setup`. Use the documented `hass.http.async_register_static_paths` and `panel_custom.async_register_panel`. Keep public asset routes free of private data. A failed setup must never leave a visible empty panel. Register the sidebar panel once the entry is ready and remove it via `frontend.async_remove_panel` at entry unload. Global handlers resolve the live entry on each call and return a translated unavailable error when it is absent. Entry unload clears listeners, subscriptions and runtime references, and releases runtime resources. Entry removal removes only this integration's Store data. Restart, reload, removal and re-add must be safe. See [custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/) and [stable panel source](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/panel_custom/__init__.py).
- **Inventory and source identity.** Scan device/entity registries at setup, then react to registry events and subscribed candidate state changes. Use registry entry IDs for source mappings so entity renames do not break settings. Use a device registry ID plus a local stable battery-set ID. On a device with compatible percentage and binary sources, tentatively group them as a single default set when the evidence is unambiguous. For ambiguous independent sources, surface a configuration state and offer explicit set assignment instead of silently merging or duplicating physical batteries. Expose orphan sources as unassigned candidates. A separate set can be created through the contextual editor. Use the HA entity/device area relation and native area/floor/label registries as applicable. Preserve source entities and keep only the small battery projection needed for the UI.
- **Telemetry.** Accept finite percentages in [0, 100] from compatible sources. Keep percent, binary-low and missing/unavailable states distinct. Binary on signals low independently of a disagreeing numeric level. A known zero remains zero. Deterministic choice is explicit selection first, then an unambiguous native battery entity. Track availability separately for known metrics. First version shows percent and binary state with supported optional metadata when reliable. Generic attribute mapping is planned; additional adapters require separate justification.
- **Storage.** Four independent HA Stores currently use format version 1: source assignments, shared informational links, manual battery type/quantity metadata, and shared display names. Concurrent shared edits are serialized by a lock; changes use explicit awaited saves before acknowledgement, not delayed writes. Legacy partial type/quantity records are preserved until explicit user replacement (joint mode in the UI); no Store version migration is claimed. Orphan metadata is keyed separately by stable source registry identity, and remains inactive rather than silently merging after device association. Existing named assignments remain compatible with the empty-string pending marker. Rebuild telemetry from HA after reload. Browser-local, per-user presentation preferences are separate from these shared Stores. Recorder history is not implemented.
- **WebSocket API.** Use native command/schema tools with a snapshot/subscription pair and bounded shared-setting commands. For each response and update, enforce read permission on the relevant source entities before composing device metadata, status or totals. Subscribe with connection-scoped teardown and recheck permissions before emitting updates. Restrict changes to shared settings to admins and validate every referenced registry ID and value. Server derives user identity from the connection, and never accepts a user ID as authority. Scope preferences to the signed-in user and never expose device data through static resources.
- **UI.** Use HA theme variables, native semantic markup and supported panel inputs. The current panel covers compact grouped cards, sortable table, details, contextual source editing, informational links and compact filters in a dialog. Include assignment of known registry sources when automatic detection is ambiguous. Standalone manual devices, validated source and attribute mappings, and notifications are planned for separately authorized increments. Keep accessible focus and status behavior in both layouts and support RTL through logical styles.
- **Sidebar localization.** The stable custom panel API accepts one shared title. Frontend 20261125.4 localizes only core panel keys in the sidebar. Use the server language via `hass.config.language`, the integration's own `common.sidebar_title` resources, and `async_get_translations`, following the general approach shown by [Vehicle Panel](https://github.com/juju35/ha-vehicle-panel/blob/main/custom_components/vehicle_panel/panel.py). Resolve the full locale, then its base, then English, against the shipped translation files. Core seeds missing translations with English, so choose the applicable catalog before loading it. Keep the public panel URL, module/custom element identifiers, and command names stable across title changes. Keep panel contents localized per user. See [custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/), [stable translation helper](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/helpers/translation.py), and [sidebar title lookup](https://github.com/home-assistant/frontend/blob/20261125.4/src/data/panel.ts).
- **Sidebar lifecycle.** The first panel resolves the general Home Assistant language during setup and reload, using the shipped full locale, base locale, then English. The supported custom panel wrapper has no documented in-place title option. Core's lower-level built-in panel function supports an update flag, but using it for a custom panel would require constructing the wrapper's private configuration. Keep the public remove/register pair for entry lifecycle. A live title refresh may involve two panel-change broadcasts and possible remount of the active view. Verify browser continuity before adopting automatic refresh or an administrator override. The route and identifiers are independent of the title. See [stable custom panel](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/panel_custom/__init__.py) and [panel removal](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/frontend/__init__.py).

## Current discovery and association

Discover enabled entity-registry entries with native battery device classes. Subscribe only to the compatible entity IDs. Track entity registry changes, including rename/removal and disabled state, and device creation or removal. Retain the source registry ID across renames. Automatically resolve a single source or one percentage/one binary source on the same device from the same config entry and subentry. Treat that complementary pair as a provisional association. Sources from distinct origins, multiple sources of one kind, and sources without a registered device need explicit association. The model accepts multiple named sets under one device. The administrator can now name a physical set for a tracked source with a device or reset it to automatic grouping. An entry-owned version 1 Store persists source registry ID to set name only. An orphan source remains visible pending manual device association.

The preview status defaults are 20% low and 5% critical. A binary low signal can override a normal percentage, and a valid zero remains critical. These are display-model thresholds only. Notification policy and device overrides are separate future work.

## Inventory WebSocket contract

All commands use the device_battery_manager/ prefix. The authoritative schemas are in [websocket.py](../custom_components/device_battery_manager/websocket.py).

- inventory and subscribe_inventory accept offset (0–1,000,000), limit (1–200, default 100), search (up to 128 characters), low_only, sort (asc/desc), order_by (device/room/level/status), group_by (none/room/status/level), summary and structured filters. Filters include states, availability, rooms, kinds, origins, assignments and optional minimum/maximum percentages. Selection lists are bounded to 100 entries of at most 128 characters. Response includes available, items, next_offset and total; optional summary includes inventory, counts, attention, groups, options and rooms. Device rows include readable battery sets, unassigned sources, device name, area, manufacturer/model and readable informational links where applicable. Orphans remain separate.
- Permission projection precedes row construction, aggregation, filters, ordering, grouping and paging. The authenticated connection supplies identity. Subscriptions acknowledge then publish an initial snapshot and changed snapshots, rechecking permissions on updates and user changes. Unload publishes unavailable; reload can recover; unsubscribe/disconnect detach listeners. See [WebSocket command guide](https://contributors.home-assistant.io/frontend/extending/websocket-api/) and [permissions](https://contributors.home-assistant.io/core/internals/permissions/).
- assign_source requires an active administrator with source read permission; source_id is a registry ID, assignment is null (automatic), empty string (pending) or a name up to 48 characters. Only eligible tracked device sources may be changed. Persist before acknowledgement.
- information_options requires admin access and a readable battery on the requested device. save_information requires an active administrator and read access, accepts device_id, fields and expected (each list up to 16 entries with registry id and label up to 60 characters), and compares expected saved fields before committing. Only eligible same-device sensor/binary sensor information is supported. These links do not affect battery evaluation.

## Current query semantics

Query order is permission projection, global filters, global ordering, then page slicing. Facets and optional totals use the same authorized projection, before applying search and filters. Within a facet, selections are alternatives. Across facets, they are cumulative. The percentage range matches any readable numeric source on the row. The displayed and sortable numeric level is the lowest readable percentage, including zero, with missing levels last in both directions. Severity order is critical, low, normal, unknown, unavailable. Equal values retain a stable name and registry-ID order. Summary counts describe authorized rows; physical sets and pending sources remain distinct in the data model.

The panel uses Lit and native buttons, form controls and dialogs, with Home Assistant theme variables. Per-user preferences are scoped to the current Home Assistant origin and user ID using browser localStorage. They are browser-local and contain only presentation settings, separate from shared assignments. Confirmed set selection reuses the existing persisted key and label, so stored names survive and do not need to be typed again. The empty string is reserved to keep a source pending, which was invalid in the previous contract. Null still restores automatic discovery. No change to identifier format or storage schema is needed for existing names. Unattached battery readings can be viewed and have manual type/quantity metadata and shared display names edited through their stable source registry identity, without turning them into a confirmed physical set. Assigning their source to a device remains future manual inclusion work.

The panel runtime has two same-origin assets: a stable JavaScript entry
and the versioned static stylesheet referenced by that build. The
process-wide HTTP setup registers the entry and the dedicated styles
directory before config-entry panel registration. Style loading
completes before the panel element is registered, and Lit adopts the
styles inside its shadow root. Home Assistant theme variables continue
to inherit into the panel. No unstyled inventory is displayed on asset
failure. See [packaged panel assets](FRONTEND.md#packaged-panel-assets)
for upgrade and failure behavior.

## First-panel reading and summary semantics

The display level keeps the reported percentage, including zero. Severity is a separate aggregate and can be affected by a binary reading. Available, partial and missing data are independent of severity. The visible results follow the active search and filters. Attention indicators cover the user's whole authorized inventory. Attention totals count readable rows with matching signals, including pending readings.

The panel uses a small selection of inline [Material Design Icons v7.4.47](https://github.com/Templarian/MaterialDesign-SVG/tree/v7.4.47/svg). The stable [Home Assistant frontend 20261125.4](https://github.com/home-assistant/frontend/blob/20261125.4/package.json) pins the same icon release. The version match supports a familiar visual vocabulary. Inline SVG works independently of Home Assistant frontend components and icon registries. Do not infer equipment type from a battery signal. See the distributed `www/mdi-license.md` for notices.


## Current panel implementation

The WebSocket query groups ACL-filtered rows after search and structured filters, then slices the globally grouped and sorted list. Group totals describe all filtered rows. Attention totals count readable rows with matching signals, including pending readings, across the authorized inventory. A device can contribute to both the low and critical counters when it exposes both signals. Availability categories describe the displayed row. Grouping by percentage uses inclusive upper bounds at 20, 50, 80 and 100 and keeps missing readings separate.

Presentation preferences and stable row-key field selections use user- and browser-specific storage. The existing `grouped` boolean migrates on read and existing column/order preferences are retained. Shared informational links use a separate versioned Store keyed by device and entity registry IDs, and updates compare the editable saved links to the editor's starting revision. The original source-assignment Store is unchanged. The integration projects only readable, enabled sensor and binary sensor links for each visible page, without adding them to the battery evaluator. One scoped state listener covers linked entities and is released on unload. Administrators may select only eligible entities belonging to the current authorized battery device. Orphans support personal presentation choices while shared source changes still require an eligible registered device.

## Native dialog conventions

Core 2026.12.0 pins frontend 20261125.4. The panel follows the leading close/back and trailing settings convention from [More Info](https://github.com/home-assistant/frontend/blob/20261125.4/src/dialogs/more-info/ha-more-info-dialog.ts) and its [dialog header](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dialog-header.ts). It uses native HTML dialogs and themed controls rather than importing frontend internals. Escape and leading navigation protect local editing drafts. Browser and system back remain owned by Home Assistant and the browser. Confirm those flows, themes and assistive technology in the lab. Advanced options are off by default and stored per user and browser, independently of authorization.


Before creating a control, review the equivalent in the pinned Home
Assistant frontend. Use documented public mechanisms first, then theme
variables and native interaction patterns, then small accessible controls.
Apply the same rule to future controls and keep frontend internals out
of the custom panel's runtime dependencies.

The header draws on [Media](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/media-browser/ha-panel-media-browser.ts),
[To-do](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/todo/ha-panel-todo.ts)
and [Map](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/map/ha-panel-map.ts).
The common toolbar and list follow the structure of the
[Devices dashboard](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/config/devices/ha-config-devices-dashboard.ts).
The dialog header reference is linked above. These tagged examples use
Home Assistant's own app bar, data table and filter elements. Their use
within the host does not establish a public custom-panel contract. The
panel keeps its documented registration and inputs and uses HTML
popover, select, details, table and dialog with HA theme tokens and
the existing licensed MDI subset.

Grouping is shared and uses the existing authorized server query for
both views. List group disclosure is local to the rendered page, with
totals supplied by the server before pagination. Ordering and direction
are changed in the toolbar and retain separate saved values for cards
and list. The structural candidate docks the filter form at the logical start on wide screens and presents it as a modal bottom sheet on narrow screens. Valid filter changes query immediately, with one shared filter state. Generation-checked subscriptions reject superseded responses. The selection persists across panel close and view changes. The same field list handles optional visibility and bidirectional movement for card fields and table columns, while preserving required columns. Native HTML checkbox and switch semantics and theme variables avoid depending on the internal `ha-*` controls. The battery outline, fill and binary mark share one SVG template. Inserting a nested HTML template for the fill produced XHTML nodes inside SVG, which browsers did not paint.

## Current module map

| Path | Responsibility |
| --- | --- |
| custom_components/device_battery_manager/__init__.py | Entry and process lifecycle |
| config_flow.py | UI setup |
| discovery.py | Source, reading, physical-set and status model |
| manager.py | Registry/state listeners, permission projection, assignment and information storage |
| websocket.py | Authenticated query and mutation contracts |
| panel.py | Static asset and sidebar registration |
| frontend/src/panel.ts | Lit panel, dialogs, query state and presentation preferences |
| www/locales/ | Local panel translations loaded on demand, separate from native integration translations |
| custom_components/device_battery_manager/www/ | Distributed build and notices |
| tests/, ha_tests/ | Unit/policy/translation and Core fixture tests |
| scripts/ | Development, branch routing, policy and compatibility tooling |

See [ADRs](adr/README.md) for rationale and [Status](STATUS.md) for verification limits.

## Approved future scope and conditional guidance

The approved first-stable requirements for manual inclusion, explicit monitoring mappings and notification policy are not implemented. HA owns communication, telemetry, registry, history, users and notification transport; this integration owns battery identity, deduplication, metadata, evaluation and its panel, with notification policy planned. Stock and replacement records remain deferred. See Specification and Roadmap for scope; this section does not authorize implementation.

Future Store format changes must preserve existing data and include migration, recovery and removal regression evidence. Do not add speculative migrations or delayed writes; evaluate write strategies against durability requirements. Use native event helpers, entry.async_on_unload, async_at_started and native timers where applicable; no custom scheduler or polling without evidence. Register actions in async_setup where applicable with native validation and translated exceptions. Quick callbacks, await I/O, executor for blocking work. No direct storage/Recorder DB access, private APIs, monkey patches, DOM manipulation, duplicate full state cache or large sensor attributes. Frontend subscriptions only as needed. Recorder history on demand, diagnostics/redaction and Repairs for actionable configuration faults (not low batteries) are conditional design guidance, not current functionality or new scope. Logs on transition, parameterized, no repeated warnings. No secrets in logs/diagnostics or telemetry; safe imports and bounded data. Native backups and recovery must be verified when applicable. Avoid speculative abstractions and empty directories. Build assets into www; no runtime external fonts. Prefer manifest requirements empty; stdlib then HA then already included dependencies; new dependency needs approval.


The offline catalog is loaded in an executor and resolves registry metadata through a bounded cache. The WebSocket response projects effective candidates and manual fields for visible physical sets only, with the full source membership checked before exposing a set override. Version-1 parts storage remains separate from assignments and informational links. A complete new customization pins both values. Legacy partial records remain readable. The reserved source-prefixed key stores orphan parts without asserting physical identity. A former orphan's values stay dormant while it belongs to a device, without being copied to a potentially unrelated set. Shared labels use a separate Store keyed by device or orphan identity. See [ADR-0008](adr/0008-offline-catalog.md).

Panel localization is documented in [ADR-0013](adr/0013-panel-localization.md). The response-only query uses the same authorized projection without panel filters or pagination. See [automation authorization](AUTOMATIONS.md) for user-context requirements and the deferred trigger.

## Frontend policy

See [Frontend architecture](FRONTEND.md) for the permanent design and upgrade-resilience requirements and [HA UI compliance](HA_UI_COMPLIANCE.md) for static findings and open verification gates. Existing implementation descriptions do not establish compliance.

## Decision evolution

[ADR-0014](adr/0014-common-toolbar-and-haui-priority.md) supersedes only the ordering placement in ADR-0012; common toolbar ordering is retained.

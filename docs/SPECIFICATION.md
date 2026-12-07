# Product specification

Device Battery Manager uses the Home Assistant domain `device_battery_manager` and the integration directory `custom_components/device_battery_manager/`. The sidebar target is **Batteries** in English and **Baterías** in Spanish. Prefer per-user localization if a supported sidebar API becomes available. With the stable custom panel API, default to the general Home Assistant language with an English fallback. The panel contents use the active user's language. See the architecture for the supported refresh and optional administrator override.

## Product goal

Let people leave battery management in the background until something needs attention. When it does, show which device needs maintenance, where it is, and the battery type and quantity needed when known. Defaults should be useful without per-device setup or regular visits to Home Assistant.

Use [User Experience First](../AGENTS.md#user-experience-first) to evaluate each workflow. Defaults should support monitoring at a glance and customization should be available on demand.

## Implemented panel

Automatic discovery covers compatible percentage and binary battery sources. The panel provides compact cards grouped by area, a sortable table, search, filters, details, contextual source assignment for tracked device sources, and browser-local presentation preferences. Authorized inventory is filtered before pagination. The current summary counts readable rows with matching signals, including pending readings. Physical battery identity remains distinct from row counts. The owner approved the visual prototype direction. Personal per-device card overrides and read-only same-device informational links are implemented; manual inclusion and semantic monitoring mappings remain planned. The common toolbar controls filters, search, grouping and sorting. The header view menu selects cards or list. Both views use the same grouping preference. The list supports collapsible groups and retains its own saved ordering. Apply, Cancel and Reset remain explicit in Filters. Final visual and functional review in isolated Home Assistant Container on Rancher Desktop remains pending. See [Status](STATUS.md).

## First stable version requirements

- **Battery readings and identity.** Treat a physical battery set as the unit and support devices with independent sets. Keep percentage, availability, health or degradation, and explicit replacement signals distinct. A binary low signal can warn at a high percentage. Preserve valid zero and show missing measurements without inventing levels. Show relevant supported metrics in details, such as runtime, voltage, temperature, charge or discharge state, and capacity. A reading can affect health or replacement status only when its meaning is reliable.
- **Type and quantity.** Use reliable native metadata and explicit associations, with a bundled offline copy of the community Battery Notes catalog where appropriate. Retain its license, attribution and provenance. The bundled catalog operates on its own without runtime network access or Battery Notes installation. Type and quantity are always shown in details and form one optional card field, off by default. An automatic/custom mode applies jointly to each set. Custom mode prefills known values and requires a valid type and positive integer quantity. Legacy partial values remain effective until explicitly replaced. An orphan reading can store descriptive values without becoming a confirmed physical set. A shared optional display name preserves the original and never modifies a Home Assistant registry. Preserve manual type and quantity corrections through catalog updates and expose uncertain matches as unconfirmed. A simple replacement summary may aggregate known types and quantities for devices requiring replacement and identify entries with missing data.
- **Manual inclusion and correction.** Add a missed registered device, map compatible percentage or binary entities or suitable attributes, correct an automatic association, or add a standalone battery-powered device without entities. Use contextual selectors and a small set of explicit semantic fields. Informational sources appear in details. Configured monitoring sources can affect status or notifications only when their semantics are validated. Keep stable identity and deduplication, permissions, validated persistent settings, and supported Home Assistant APIs. Age alone does not establish a low battery.
- **Presentation.** Keep area visible and support a contextual gear for the selected device. Cards inherit general display preferences and allow individual overrides or a reset to inherited settings. Offer supported fields and show all relevant available data in complete details. Separate shared device configuration from each user's presentation settings. Preserve accessible, localized and responsive interaction.

## Notifications (mandatory before stable)

Use native Home Assistant notification mechanisms and one or more explicitly configured compatible destinations, including existing third-party channels such as SMS. Offer individual or grouped alerts for low and critical percentages, binary low, reliably measured degradation with a configured condition, and explicit replacement signals. Use reasonable default percentage thresholds with global settings and per-device overrides where applicable. Include the device, area, level or reason, and known type and quantity. Never send without a configured destination.

Preserve deduplication, configurable reminders, quiet hours where applicable, recovery handling, and restart reconciliation. Keep state across restarts and isolate destination failures with bounded retries and concurrency. Keep persistent notification IDs stable, update on meaningful changes, and reconcile dismissal with configured repeat behavior. Missing or unavailable readings do not establish recovery. Recheck active conditions before delayed sends. Confirm notification defaults and API choices during the authorized increment. Earlier proposals include 20% low, five points of recovery hysteresis capped at 100%, five minutes of debounce with critical bypass, per-device alerts enabled by default, grouped repeats, and a bounded history of 100 notification events. Retain recipient language, destination testing, and independent delivery state where applicable. An accepted Home Assistant action does not establish delivery. The existing display thresholds are not an approval of notification defaults.

## Deferred beyond first stable

Home stock and purchasing, shopping lists, replacement dates and history, mandatory change logging, exhaustion predictions, consumption learning and advanced statistics, and reminders based only on battery age. Defer storage, interfaces and data structures for those features until a concrete need is approved. No generic rule, formula, automation or device management engine.

## Boundaries

Keep operation local with Home Assistant OS and Container support and no Supervisor dependency, mandatory YAML, telemetry or external runtime service. Preserve migrations and degrade gracefully when data, catalog matches or individual channels are unavailable. Use isolated Home Assistant Container for authorized validation and retain mandatory compatibility, security, accessibility and release gates.

## Presentation non-regression

Retain selectable table/list and card views, grouping, sorting, filtering, field customization and browser-local preferences. Visual alignment must preserve inventory semantics, shared settings and authorization.

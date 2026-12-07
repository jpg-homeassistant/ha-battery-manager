# Home Assistant frontend component catalog

This is the canonical investigation and reuse catalog. [Frontend](FRONTEND.md)
owns project policy, the [audit and official source register](HA_UI_COMPLIANCE.md#official-source-register)
own guidance and findings, and [Validation](VALIDATION.md#owner-validation-of-0ea2ab2)
owns execution and owner acceptance evidence.

Reviewed 2026-12-07 against [Core 2026.12.0's frontend pin](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/frontend/manifest.json)
and frontend [20261125.4](https://github.com/home-assistant/frontend/tree/20261125.4)
(commit `088640642c8c27ea762641867c4ce07c1d01d5bd`). The source column
records observed implementation surfaces, including component-local hooks
where established. It is not a public API inventory.

## Common contract and evidence for each entry

Apply the [claim statuses](RESEARCH.md#claim-statuses) separately to each row.
An exact source path or identifier is OBSERVED where the tag shows it.
The attempted `ha-search-input` source name is NOT_FOUND in the inspected
tag tree; the Devices use of `ha-input-search` is VERIFIED by its exact
import and render path. Public external contract, loader availability,
stable/beta compatibility and real-HA behavior are UNVERIFIED unless
evidence is identified individually. Reuse remains unapproved for all rows. Risk is elevated when a component depends on host routing,
context, managers or data, and otherwise remains an integration risk.
Direct-entry registration, lazy-loading dependencies and stability through
the project's stable/beta matrix have not been verified. A source import
or observed registration does not guarantee availability on another route
or version. Native appearance, theme inheritance, localization, RTL,
keyboard, touch and assistive-technology behavior in the external panel
remain unverified. For each proposal, record inputs, attributes, events,
slots, theme hooks, actual loader and transitive dependencies, compressed
and raw size effects, applicable version coverage and lab evidence.
Unlisted surfaces and exact behavior are pending investigation.

At `0ea2ab2`, the local fallbacks are in `frontend/src/panel.ts`. Synthetic
and official frontend validation apply to those fallbacks. They do not
validate actual use of these components. Owner visual acceptance failed.

| Component and purpose | Tagged implementation and observed surface | Native reference and design guidance | Risk and accessible fallback |
| --- | --- | --- | --- |
| ha-top-app-bar-fixed — shell/header | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-top-app-bar-fixed.ts). Header/sub-row sizing uses `--header-height` and `--sub-row-height`. | Media header, SRC-009/035 | High, host layout. Semantic header and theme-aware shell. |
| ha-menu-button — sidebar toggle | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-menu-button.ts). Fires `hass-toggle-menu`; no external contract established. | Media / shell, SRC-002/009 | High, host event. Retain safe navigation fallback until a supported mechanism is established. |
| ha-button — action | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-button.ts). Label, start/end slots, `aria-pressed`, button height/radius; wraps Web Awesome. | Shared controls, SRC-017 | Integration risk. Themed native button with visible focus. |
| ha-icon-button — icon action | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-icon-button.ts). Path, label, disabled, selected and link options. | Media overflow, SRC-006/017 | Integration risk. Labelled native button and decorative SVG. |
| ha-icon — icon lookup | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-icon.ts). `icon` input; lookup dependency to verify. | Shared icon patterns, SRC-024 | High, icon resolver. Existing bundled SVG and text labels. |
| ha-svg-icon — SVG path | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-svg-icon.ts). Path, secondary path and view box. | Native icon actions, SRC-024 | Integration risk. Existing inline SVG. |
| ha-dropdown — anchored menu | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown.ts). Native implementation wraps the Web Awesome dropdown base; trigger relationship and event inheritance require review. | Media view and Devices toolbar/menu, SRC-027 | High, inherited behavior and Web Awesome. Native popover/buttons, conditional CSS anchors. |
| ha-dropdown-item — menu option | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown-item.ts). Selected and indeterminate properties. | Media view and Devices grouping/sort, SRC-027 | Integration risk. Labelled native button with selected state. |
| ha-search-input — proposed name | No source file by that name in the tag. Devices uses [ha-input-search](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/input/ha-input-search.ts), which `ha-data-table` imports and sizes with height/radius hooks. | Devices search, SRC-020 | Integration risk. Labelled native search input and independent live result count. Verify source-level event and clear contract before proposing reuse. |
| ha-checkbox — choice | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-checkbox.ts). Label and hint slots; size, border, fill and touch-target styling hooks. | Devices filter options, SRC-006/032 | Integration risk. Labelled native checkbox. |
| ha-expansion-panel — disclosure | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-expansion-panel.ts). Expanded/outlined, header/secondary, no-collapse; expanded change events. | Filter category pattern, SRC-021/032 | Integration risk. Native details and summary. |
| ha-filter-pane — adaptive container | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane.ts). Default filter slot, narrow, label, count and resultCount; clear and close events; width hook. | Devices filter pane / sheet, SRC-035 | High, container composition and sheet dependency. Local native dialog with shared filter state. |
| ha-filter-pane-chip — pane trigger | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane-chip.ts). Label, path, count, active and disabled. | Devices filters, SRC-017/023 | Integration risk. Labelled native disclosure with a separate count. |
| ha-bottom-sheet — mobile filters | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-bottom-sheet.ts). Height/max dimensions, radius, surface and scrim hooks; lifecycle review pending. | Devices mobile pane, SRC-005/035 | High, focus, scroll and host overlays. Native modal dialog styled as a sheet. |
| ha-data-table — inventory | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts). Rows, grouping and sorting implementation, search import and table background hook. | Devices inventory, SRC-020/021/035 | High, data and layout assumptions. Semantic table, aria-sort and native group disclosure. |
| hass-tabs-subpage-data-table — routed inventory layout | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/hass-tabs-subpage-data-table.ts). Host subpage/data-table composition; embedded-use slots and events pending. | Devices dashboard layout, SRC-009/035 | High, host routing and layout. Local shell plus semantic inventory. |
| ha-dialog — modal and actions | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dialog.ts). Width, radius, surface and scrim hooks; lifecycle integration pending. | Dialog and sheet conventions, SRC-005/032/034 | High, host dialog lifecycle. Native dialog and explicit focus/draft handling. |
| ha-switch — toggle | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-switch.ts). Track width/height and thumb size/color hooks. | Toggle design, SRC-018 | Integration risk. Existing labelled native input with switch semantics. |
| ha-card — content surface | [Source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-card.ts). Header and raised inputs; actual theme inheritance and slots pending review. | Dashboard card surface, SRC-022 | Integration risk. Local themed card with native actionable element where appropriate. |

## Versioned native comparisons

- [Media](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/media-browser/ha-panel-media-browser.ts) supplies the header, icon-only overflow and view-selection reference.
- [Devices dashboard](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/config/devices/ha-config-devices-dashboard.ts) supplies toolbar, grouping, sorting, inventory and authorized-result search patterns. Follow the [table](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts) for row/group layout and search hooks.
- [Floor/area filters](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-floor-areas.ts) and [integration filters](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-integrations.ts) illustrate category grouping, checkboxes and clearing. The filter-pane and bottom-sheet sources above show the desktop width and mobile height hooks. Treat measurements as tag-specific evidence.

## Owner laboratory investigation, pending approval

Use a fresh direct entry to Batteries in the isolated lab. In the browser
console read `customElements.get(name)` for the names in the catalog
(including both search spellings). Record the version, route, order and
presence or absence. Visit Media, then Devices, repeating the reads on
each route and after returning to Batteries. Use a fresh session to
distinguish lazy registration from unconditional availability. Do not
force imports, inspect private Shadow DOM, change app state through the
console or infer a contract from a non-undefined result. No results have
been collected. Correlate any future results with tagged imports, official
documentation and the COMP-001 window before seeking approval for reuse.

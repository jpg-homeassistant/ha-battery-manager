# Frontend architecture and upgrade resilience

Owner-ratified requirements (2026-12-07; [ADR-0014](adr/0014-common-toolbar-and-haui-priority.md)); policy published at `a0db48c06149b0dcc9ac0bd7866efee044015330`. The published H-01/H-02 checkpoint passed official automated checks. Owner visual acceptance failed. Validation execution and publication require separate authorization.

## Design authority

Follow [official custom panel guidance](https://contributors.home-assistant.io/frontend/custom-ui/panel/), [design foundations](https://contributors.home-assistant.io/design/foundations/), [components](https://contributors.home-assistant.io/design/components/) and [theming](https://contributors.home-assistant.io/frontend/architecture/theming/). Consult [the compliance audit](HA_UI_COMPLIANCE.md) for exact versions, source references, applicability and exceptions. Documentation and tagged implementation evidence do not automatically establish a supported public JavaScript API.

## Home Assistant First design procedure

Before introducing or modifying a control:

1. Identify the functional need and the behavior to preserve.
2. Consult current official custom-panel, design and development guidance in the [source register](HA_UI_COMPLIANCE.md#official-source-register).
3. Consult the [native component catalog](HA_UI_COMPONENTS.md).
4. Inspect the matching native implementation at the supported frontend tag.
5. Apply [Evidence-first verification](RESEARCH.md#evidence-first-verification). Verify the exact identifier and source path before listing a component as a viable reuse candidate. Establish the external contract, direct-entry availability and compatibility as separate claims.
6. Prefer supported native components and documented inherited theme hooks.
7. Justify local controls and record exceptions. Obtain owner approval and document risks before adopting any internal component.
8. Preserve accessibility, localization, RTL, responsive behavior and themes.
9. Add applicable regression coverage and define real-HA acceptance for the block.
10. Update the catalog, references and traceability with exact evidence.

Private imports, private Shadow DOM dependencies, another visual library
and a duplicate Web Awesome distribution are outside the approved design
boundary. Follow [Roadmap](ROADMAP.md#ha-ui-work-sequence) for block approval.

## Required implementation principles

- Prefer supported public contracts; otherwise use semantic native HTML and documented inherited theme hooks. No private frontend imports, Shadow DOM traversal or undocumented event dependencies solely to imitate HA.
- Let HA own the panel background. Use documented toolbar and table background hooks, preserving legacy theme fallbacks. Support images, gradients, light/dark and dynamic theme changes without a separate theme engine.
- Inherit typography, spacing, radius, semantic color and motion tokens where applicable. Keep fallback styles minimal and centralized. Component-local hooks require scope and availability checks.
- Preserve selectable table/list and card views, grouping, ordering, filters, field customization and persisted preferences. Preserve existing backend semantics and authorization boundaries.
- Preserve native dialog semantics, draft protection, focus return, keyboard navigation, accessible labels, status feedback, RTL and localization. Apply the stronger requirements in [QUALITY](QUALITY.md). Avoid duplicate safe-area padding.
- Preserve the 65,000-byte limit on raw packaged JavaScript. Separate packaged non-executable CSS is owner-approved and is measured separately. No new dependency or budget change without approval.

## Compatibility and maintenance

Use [COMPATIBILITY](COMPATIBILITY.md) and COMP-001, not a parallel scheduler. Check official release notes, exact Core/frontend pairing, contract availability and migration requirements. The declared minimum remains Core 2026.12.0. Older validation targets are not declared installation support. Missing optional visual hooks must degrade safely; missing required APIs must be investigated without bypassing security. Record exact SHA and version evidence, distinguishing static review, synthetic browser checks and real HA acceptance. No claim of guaranteed future compatibility.

## Open gates

Public sidebar toggle mechanism remains unconfirmed. Do not treat hass-toggle-menu implementation as a supported external API. Runtime inheritance, themes, mobile layout, accessibility and navigation remain unverified. Consult the audit before implementing corrections. Both views and all existing behavior are acceptance gates.

## Requirement ownership

HAUI-REQ-001–006 define the audit, applicability, public-contract, theme inheritance, centralized fallback and private-API boundaries above. HAUI-REQ-007 is governed by COMPATIBILITY; HAUI-REQ-008 by QUALITY; HAUI-REQ-009 by TRACEABILITY; HAUI-REQ-010 by AGENTS. See the audit for the identifier mapping and evidence. Existing ADR-0001, 0006, 0007, 0009 and 0011 remain applicable.


The structural candidate separates the full-width shell from inventory
padding and uses a shared native popover pattern for view, grouping and
order. See the [tagged component catalog](HA_UI_COMPONENTS.md)
for applicability and follow-up checks.

## Packaged panel assets

Vite emits the stable `panel.js` entry and a content-hashed
`styles/panel-<hash>.css` from the same build. The module resolves the
stylesheet relative to its own URL, including on direct panel entry.
Both assets are local, and Home Assistant serves the styles directory
alongside the module. The browser fetches the stylesheet before
registering the panel element. Lit attaches the stylesheet to the
panel's shadow root, with theme tokens resolved by the browser.

On HTTP, network, timeout, empty-body or MIME failure the panel renders
a native localized diagnostic with the asset path and a Reload page
action. It does not open inventory subscriptions or render the inventory
without its styles. Reloading starts a fresh document. If an upgrade is
still in progress or stale assets persist, finish installing the matching
pair, restart Core as needed for the static route, and refresh the
full Home Assistant page, using a hard refresh if necessary.

A stylesheet filename is immutable once published. Old loaded tabs can
keep the old stylesheet in memory. An old script that requests a removed
hash receives the diagnostic and must refresh. Deploy the build as a
pair and remove obsolete hashed files from the installed package after
replacing the entry. File-by-file updates are not atomic.

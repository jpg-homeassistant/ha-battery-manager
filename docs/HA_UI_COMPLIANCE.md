# Home Assistant frontend and custom-panel alignment audit

**Project:** Device Battery Manager (`jpg-homeassistant/ha-battery-manager`)\
**Original audit baseline:** `feature/initial-integration` at `2c7429565c808183fa99c1bd5c78db92425a783e`\
**Audit started:** 2026-12-07\
**Status:** Consolidated source register, historical audit and checkpoint-specific findings.\
**Scope:** Public custom-panel contracts, applicable Home Assistant design guidance, theme integration, keyboard/accessibility, visual lifecycle and compatibility. This consolidation is documentation-only.

## Current disposition and reading guide

The current published runtime baseline is `0ea2ab2`. H-01 and H-02
are implemented and passed owner official automated checks. The owner
rejected real-HA visual acceptance. H-03 and internal component reuse
remain pending, with reuse unapproved. Start with [Status](STATUS.md)
and [Validation](VALIDATION.md#owner-validation-of-0ea2ab2). The dated
audit sections below preserve earlier evidence. Old workspace statements,
proposals and instructions are historical.

Do not treat unreviewed guidance, component-local hooks or internal events as verified public contracts. Keep unresolved applicability and runtime checks open. No implementation or publication authority follows from this audit.

## Official source register

Reviewed 2026-12-07. Living guidance is not version-pinned; upstream
revision dates are unknown unless recorded in the historical evidence.
All URLs below resolved on review. Existing detailed reviews and their
limitations are preserved in the dated sections. Design and contributor
guidelines inform the external panel where applicable. Host architecture
and tagged source document internal behavior. The external custom-panel
contract starts at SRC-002. See [component catalog](HA_UI_COMPONENTS.md)
for tagged paths and approval boundaries. Apply the [claim status vocabulary](RESEARCH.md#claim-statuses) to each current claim. Historical register descriptions retain their original scope; a resolved URL alone establishes access.

| Source ID | Canonical URL | Applicability and audit mapping | Review or follow-up |
| --- | --- | --- | --- |
| HAUI-SRC-001 | https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/ | 2026.11 migrations and panel background / AUD-003,009 | Carried forward; see earlier audit sections |
| HAUI-SRC-002 | https://contributors.home-assistant.io/frontend/custom-ui/panel/ | External custom-panel registration and inputs / AUD-001,008 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-003 | https://contributors.home-assistant.io/frontend/architecture/theming/ | Theme variables and inheritance / AUD-003–005 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-004 | https://contributors.home-assistant.io/blog/2026/11/25/frontend-component-updates-2026.12/ | 2026.12 migration and removed internals / AUD-009,022 | Carried forward; see earlier audit sections |
| HAUI-SRC-005 | https://contributors.home-assistant.io/design/components/dialog/ | Dialog, controls and forms / AUD-006,013–015,018 | Carried forward; see earlier audit sections |
| HAUI-SRC-006 | https://contributors.home-assistant.io/design/foundations/accessibility/ | Accessible design foundations / AUD-004–007,011 | Carried forward; see earlier audit sections |
| HAUI-SRC-007 | https://contributors.home-assistant.io/design/foundations/typography/ | Accessible design foundations / AUD-004–007,011 | Carried forward; see earlier audit sections |
| HAUI-SRC-008 | https://contributors.home-assistant.io/design/foundations/spacing/ | Accessible design foundations / AUD-004–007,011 | Carried forward; see earlier audit sections |
| HAUI-SRC-009 | https://contributors.home-assistant.io/frontend/architecture/routing-and-panels/ | Panel routing and native shell / AUD-001,008 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-010 | https://github.com/home-assistant/frontend/tree/20261125.4 | Tagged native implementation (see component catalog) / AUD-001–022 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-011 | https://contributors.home-assistant.io/design/components/ | Component design index / AUD-012–020 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-012 | https://contributors.home-assistant.io/design/foundations/ | Design foundations index / AUD-004–007,011 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-013 | https://www.home-assistant.io/integrations/frontend/#defining-themes | User theme definition and modes / AUD-003–005 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-014 | https://contributors.home-assistant.io/marketplace/guides/themes/ | Theme authoring and packaging context / AUD-003–005 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-015 | https://contributors.home-assistant.io/marketplace/reference/theme-variables/ | Theme variable reference and documented scope / AUD-003–005 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-016 | https://contributors.home-assistant.io/frontend/development/guidelines/ | Contributor development conventions / AUD-002,021–022 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-017 | https://contributors.home-assistant.io/design/components/button/ | Button hierarchy and states / AUD-012 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-018 | https://contributors.home-assistant.io/design/components/switch/ | Dialog, controls and forms / AUD-006,013–015,018 | Carried forward; see earlier audit sections |
| HAUI-SRC-019 | https://contributors.home-assistant.io/design/components/select-box/ | Dialog, controls and forms / AUD-006,013–015,018 | Carried forward; see earlier audit sections |
| HAUI-SRC-020 | https://contributors.home-assistant.io/design/components/input/ | Dialog, controls and forms / AUD-006,013–015,018 | Carried forward; see earlier audit sections |
| HAUI-SRC-021 | https://contributors.home-assistant.io/design/components/list/ | Inventory presentation references / AUD-016–020 | Carried forward; see earlier audit sections |
| HAUI-SRC-022 | https://contributors.home-assistant.io/design/dashboards/todo-list-card/ | Inventory presentation references / AUD-016–020 | Carried forward; see earlier audit sections |
| HAUI-SRC-023 | https://contributors.home-assistant.io/design/components/badge/ | Inventory presentation references / AUD-016–020 | Carried forward; see earlier audit sections |
| HAUI-SRC-024 | https://contributors.home-assistant.io/design/components/state-icon/ | Inventory presentation references / AUD-016–020 | Carried forward; see earlier audit sections |
| HAUI-SRC-025 | https://contributors.home-assistant.io/design/foundations/color/ | Accessible design foundations / AUD-004–007,011 | Carried forward; see earlier audit sections |
| HAUI-SRC-026 | https://contributors.home-assistant.io/design/components/tooltip/ | Feedback, state and UI text / AUD-015,018–019 | Reviewed in revision 7 |
| HAUI-SRC-027 | https://contributors.home-assistant.io/design/components/dropdown/ | Dropdown trigger, placement and items / AUD-012,015 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-028 | https://contributors.home-assistant.io/design/components/alert/ | Feedback, state and UI text / AUD-015,018–019 | Identified in revision 7; detailed review pending |
| HAUI-SRC-029 | https://contributors.home-assistant.io/design/components/spinner/ | Feedback, state and UI text / AUD-015,018–019 | Identified in revision 7; detailed review pending |
| HAUI-SRC-030 | https://contributors.home-assistant.io/design/components/progress-button/ | Feedback, state and UI text / AUD-015,018–019 | Identified in revision 7; detailed review pending |
| HAUI-SRC-031 | https://contributors.home-assistant.io/design/ | Design index / AUD-002 | 2026-12-07: index reviewed; use for future inventory changes. |
| HAUI-SRC-032 | https://contributors.home-assistant.io/design/patterns/forms/ | Dialog, controls and forms / AUD-006,013–015,018 | 2026-12-07: detailed review; upstream updated 2026-10-12. |
| HAUI-SRC-033 | https://contributors.home-assistant.io/design/patterns/empty-states/ | Feedback, state and UI text / AUD-015,018–019 | 2026-12-07: URL resolved; detailed review pending. |
| HAUI-SRC-034 | https://contributors.home-assistant.io/design/patterns/confirmations/ | Feedback, state and UI text / AUD-015,018–019 | 2026-12-07: URL resolved; detailed review pending. |
| HAUI-SRC-035 | https://contributors.home-assistant.io/design/foundations/layout/ | Accessible design foundations / AUD-004–007,011 | 2026-12-07: URL resolved; detailed review pending. |
| HAUI-SRC-036 | https://contributors.home-assistant.io/design/foundations/motion/ | Accessible design foundations / AUD-004–007,011 | 2026-12-07: URL resolved; detailed review pending. |
| HAUI-SRC-037 | https://contributors.home-assistant.io/design/patterns/loading/ | Feedback, state and UI text / AUD-015,018–019 | Consulted 2026-12-07. Select feedback according to pending region or action; use local busy button for in-place operations. Existing progress and summary evidence in revision 8; preserve duplicate-submit guard and reduced motion. |
| HAUI-SRC-038 | https://contributors.home-assistant.io/design/patterns/errors/ | Feedback, state and UI text / AUD-015,018–019 | Consulted 2026-12-07. Distinguish persistent contextual errors, transient feedback and repair issues by scope and persistence. No new repair subsystem or private toast API authorized. Detailed sub-sections still to verify. |
| HAUI-SRC-039 | https://contributors.home-assistant.io/design/ui-text/ | Feedback, state and UI text / AUD-015,018–019 | Consulted 2026-12-07. Use consistent product terminology, sentence case, concise active wording, American English source strings and complete translatable sentences with placeholders. Review EN/ES catalogs and accessible labels; avoid concatenated translated fragments. Individual UI text guides remain pending. |
| HAUI-SRC-040 | https://contributors.home-assistant.io/frontend/architecture/ | Frontend architecture map (host context) / AUD-021 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |
| HAUI-SRC-041 | https://contributors.home-assistant.io/frontend/architecture/components/ | Component architecture and reuse guidance (host context) / AUD-008,021 | Official entry reviewed for the listed scope; component API and runtime evidence tracked separately. |

## Historical audit findings (2026-12-07)

Owner ratification: [ADR-0014](adr/0014-common-toolbar-and-haui-priority.md). Historical assessments below are subordinate to this table. Severity denotes review priority, not demonstrated runtime failure. All code evidence is at the baseline; source register and tagged comparisons remain below. Unverified applicability is not compliance.

| Audit ID | Current disposition / priority | Evidence and applicability | Required closure |
| --- | --- | --- | --- |
| HAUI-AUD-001 | Partial / P1 | panel.py registration; panel.ts hass/narrow; custom panel guidance | Lifecycle, routing and mobile sidebar contract |
| HAUI-AUD-002 | Partial / P1 | AGENTS and native design guidance | Individual applicable guidance and exceptions |
| HAUI-AUD-003 | Confirmed static deviation / P1 | panel.ts:144; 2026.11 migration; applicable host background | Remove obscuring background; real themes and sticky contrast |
| HAUI-AUD-004 | Alignment opportunity / P1 | panel.ts hardcoded values; typography/spacing; sampled tags | Map inherited tokens; verify theme behavior, not presumed failure |
| HAUI-AUD-005 | Risk / P1 | panel.ts focus and color-scheme; accessibility/theming | Contrast, focus and dynamic theme tests |
| HAUI-AUD-006 | Static design divergence / P1 | panel.ts dialog geometry; dialog guidance | Geometry and behavior separately; focus/drafts/mobile |
| HAUI-AUD-007 | Partial / P1 | panel.ts logical layout; localization fixtures | Manual accessibility, RTL, reflow |
| HAUI-AUD-008 | Partial / P1 | Lit/native controls; custom panel guidance | Public API and browser baseline; sidebar blocked pending contract |
| HAUI-AUD-009 | Maintenance / P1 | 2026.11/12 migration; COMP-001 | Exact stable/beta review |
| HAUI-AUD-010 | Documentation candidate / P1 | TRACEABILITY and AGENTS | Independent review and authorized publication |
| HAUI-AUD-011 | Partial or applicability pending / P2 | Color, typography, spacing, layout, motion | Token mapping at exact frontend tag, semantic battery colors, responsive and reduced motion; exact source and runtime evidence as applicable |
| HAUI-AUD-012 | Partial or applicability pending / P2 | Button, dropdown, progress button | Toolbar, view popover, actions, busy/disabled states, keyboard; exact source and runtime evidence as applicable |
| HAUI-AUD-013 | Partial or applicability pending / P2 | Select box, switch, text input, textarea, slider, color picker | Inventory filters, preferences, search and edit controls; justify unused controls as N/A after inventory; exact source and runtime evidence as applicable |
| HAUI-AUD-014 | Partial or applicability pending / P2 | Area/device/entity pickers, form, selector | Existing selection workflows, permissions, labels and validation; no new feature scope; exact source and runtime evidence as applicable |
| HAUI-AUD-015 | Partial or applicability pending / P2 | Adaptive dialog, dialog, alert, spinner, tooltip, tip | Detail/filter/presentation dialogs, status feedback, focus and touch; exact source and runtime evidence as applicable |
| HAUI-AUD-016 | Partial or applicability pending / P2 | Badge, label badge, state icon, bar, gauge, select menu, controls, control scrubber | Battery indicators and filter counts; distinguish binary, unknown and percentage; justify irrelevant controls; exact source and runtime evidence as applicable |
| HAUI-AUD-017 | Partial or applicability pending / P2 | Expansion panel, faded, list, marquee text | Group disclosure, long names, table/list semantics and overflow; exact source and runtime evidence as applicable |
| HAUI-AUD-018 | Partial or applicability pending / P2 | Forms and validation, loading, empty states, errors/messages, confirmations/undo | Drafts, failures, retry, empty inventory versus no matches; preserve current semantics; exact source and runtime evidence as applicable |
| HAUI-AUD-019 | Partial or applicability pending / P2 | UI text: buttons/labels, messages, remove/delete/add/create | EN/ES terminology, action clarity and accessible names; exact source and runtime evidence as applicable |
| HAUI-AUD-020 | Partial or applicability pending / P2 | Dashboard cards, More Info | Compare relevant entity/area/tile cards and detail patterns; dashboard-only contracts not presumed applicable; exact source and runtime evidence as applicable |
| HAUI-AUD-021 | Partial or applicability pending / P2 | Frontend architecture: components/Lit, hass, data layer, translations, routing | Lifecycle, update cost, user language, navigation, public/private boundary; exact source and runtime evidence as applicable |
| HAUI-AUD-022 | Partial or applicability pending / P2 | Frontend development and migration guidance | Supported-series/browser matrix, dependency and bundle budget, existing compatibility infrastructure; exact source and runtime evidence as applicable |

## Authority and decision rules

1. The Home Assistant contributors' documentation is normative design guidance where applicable. It is not automatically a stable, public JavaScript API contract.
2. Compare published guidance, the exact supported Home Assistant/Core/frontend release and our exact source before deciding to import an `ha-*` element. Internal use by Home Assistant does **not** establish a public API.
3. Prefer supported public contracts, inherited HA design tokens and theme variables, native semantic HTML and small centralised fallbacks, in that order. Never depend on private Shadow DOM structure or silently change persisted settings/security behaviour.
4. Classify each applicable recommendation as **verified**, **deviation**, **unverified**, **not applicable** (justified), or **blocked** (reason and owner decision). A synthetically passed assertion is not visual or screen-reader acceptance.
5. The frontend raw bundle cap stays at **65,000 B**. Candidate is **64,972 B**, leaving **28 B**. Do not inflate the cap, hide code or compromise accessibility; quantify deduplication/refactoring before any new UI dependency.
6. Track the page revision/date and the tested HA frontend tag. Re-audit relevant release notes before adopting a newer HA version. Keep feature code changes in a separate authorised increment; do not activate CI schedules or real-lab validation here.

## Preliminary compliance matrix

| ID | Relevant official guidance | Existing evidence at baseline | Assessment / next action |
| --- | --- | --- | --- |
| HAUI-AUD-001 | Public custom-panel registration and supported inputs | `custom_components/device_battery_manager/panel.py` calls `panel_custom.async_register_panel` with `webcomponent_name`, `frontend_url_path`, `module_url`; `frontend/src/panel.ts` exposes `hass` and `narrow`. | **Partially verified statically.** Confirm supported `hass`/`narrow` lifecycle and mobile-sidebar access. Browser navigation is not yet verified. |
| HAUI-AUD-002 | Prefer applicable native UI/design guidance and record exceptions | `AGENTS.md` includes `Native Home Assistant UX`; `docs/ARCHITECTURE.md` explains native HTML over internal components. | **Documented principle, audit incomplete.** Record each exception and supporting public-contract evidence; do not label all internal `ha-*` tags public. |
| HAUI-AUD-003 | Allow global panel theme background to show | `frontend/src/panel.ts` styles `:host { background: var(--primary-background-color, #fff); }`. | **Confirmed deviation.** The 2026.11 frontend guidance explicitly says to remove a host background that obscures panel themes. Also assess the sticky `.inventory-header` and `.table` surfaces using `--ha-panel-toolbar-background` and `--ha-data-table-background`, with readable fallbacks. |
| HAUI-AUD-004 | Use design tokens for typography, spacing, radii, semantic colors and motion | Main stylesheet uses `font-size: 1.35rem`, `padding: .55rem`, `gap: .55rem`, `border-radius: .5rem` and older theme variables; no `--ha-*` token references found in the complete TypeScript source. | **Confirmed visual-architecture gap.** Prefer verified `--ha-font-*`, `--ha-space-*`, `--ha-border-radius-*` and semantic colors, retaining legacy theme-variable compatibility where users' themes depend on it. Do not blindly replace theme-overridable colors with palette constants. |
| HAUI-AUD-005 | Use colour/focus that follows HA theme, including custom themes | `:focus-visible { outline: 2px solid currentColor; }`; `:host { color-scheme: light dark; }`, plus native HTML controls. | **Unverified theme/focus alignment.** Investigate `--ha-color-focus`, contrast, high-contrast and how `color-scheme` tracks the user's HA theme rather than only OS preference. Test before asserting failure. |
| HAUI-AUD-006 | Dialog layout, sizing, scrolling, focus, reduced motion and guarded dismissal | HTML `dialog`, 32rem width, 1rem radius, 0.75rem padding, 85dvh height and scrollable body. | **Confirmed divergence from published design specifications; functional conformance unverified.** Compare against 580px medium width, 24px radius, mobile fullscreen at <=450px or <=500px height, 48px close target, scroll divider, header/footer padding, focus return and unsaved-draft safeguards. Use public CSS tokens if supported; retain safe native dialog semantics. |
| HAUI-AUD-007 | RTL, translated labels, responsive layouts and accessible semantics | Logical CSS properties and `lang`/`dir`, translated UI labels, native `<button>`, `<select>`, `<details>`, `<dialog>`. Synthetic fixtures cover some 360px and RTL scenarios. | **Partially covered, not accepted.** Review screen readers, focus not obscured by sticky bars, menu state/navigation, grouping disclosure, reduced motion and 320px reflow. Some locales remain unimplemented; EN/ES is current validation scope. |
| HAUI-AUD-008 | Use public panel APIs; avoid private component and DOM dependencies | Built frontend uses Lit and native popover/dialog/details; no private HA frontend component imports found in the reviewed panel. | **Favourable static indication.** Verify cross-version API and Popover support at the supported browser baseline; examine navigation/route handling without assuming internal `navigate()` is public to custom panels. |
| HAUI-AUD-009 | Read new frontend release notes before adopting a version | Official 2026.11 migration removes `ha-formfield`, `--mdc-typography-*`, and introduces panel background tokens; 2026.12 publishes further component removals. | **New maintenance obligation.** Check official release notes and tagged source for each supported series, record impact and migration decisions. No need to add a parallel service or scheduled workflow until approved. |
| HAUI-AUD-010 | Keep an auditable requirement-to-code-to-evidence chain | `docs/TRACEABILITY.md`, `docs/QUALITY.md`, `.agent/*` already provide infrastructure, but no `HAUI-*` entries were found in traceability. | **Pending documentation integration.** Add this matrix, its precise references and statuses to the permanent documentation, and add links from `docs/README.md`, `AGENTS.md` and traceability after DOC-001 link verification. |

## First confirmed issue: theme background (P1, before visual acceptance)

**Source:** [Frontend component updates in 2026.11, 2026-10-28](https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/). The migration explicitly warns custom-panel authors against painting an opaque host background over the frontend's panel background. It also introduces `--ha-panel-background`, `--ha-panel-toolbar-background` and `--ha-data-table-background`.

**Observed code:** `frontend/src/panel.ts`, `static override styles`, host background; `.inventory-header` uses `--primary-background-color` and the table header uses `--secondary-background-color`.

**Expected correction:** remove the host background; review sticky toolbar and table surfaces against the new theme variables, with safe fallbacks; check custom image/gradient background, default light/dark, readable contrast and scrolling. A static substitution alone does not demonstrate visual acceptance.

## Other important audit observations

- **Static native controls are not necessarily an error.** Home Assistant's accessibility guidance encourages native controls and `ha-*` controls; we should not replace well-behaved HTML controls merely to imitate internals. Check visible semantics, focus and compatibility case by case.
- **The dialog gap is not only aesthetics.** HA publishes behaviour for focus, Escape, reduced motion, draft protection and mobile fullscreen as well as geometry. Assess those behaviours individually.
- **The heading/grouping UI passed the reported synthetics but has not been accepted in real HA.** The current group collapse uses a `tbody:has(details:not([open])) tr + tr` CSS selector; the one-item grouping fixture checks a collapse, but multiple groups, pagination and real assistive technology remain review targets. No defect is asserted here without reproducing it.
- **`color-scheme: light dark` should be evaluated:** the native select/input/dialog appearance could follow OS color preference differently from a HA user-selected theme. It remains a risk hypothesis, not a confirmed mismatch.
- **Bundling is critical:** an implementation can be compliant while avoiding private runtime dependencies; nevertheless a 28-byte margin is insufficient for subsequent code changes. Assess meaningful code simplifications instead of moving code out of the measured bundle.
- **Sidebar/title contracts:** public `panel_custom` exposes a single sidebar title. Current server-language title differs from per-user panel strings; this is documented as an official API limitation, not an automatic compliance failure. Verify contemporary docs and exact tagged Core before revisiting.
- **Do not mix Supervisor apps with integration custom panels.** App ingress, app logo requirements and add-on hardening guidance are not directly applicable to this integration's `panel_custom` registration.

## Primary official references (verified 2026-12-07)

- [Custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/) — panel inputs (`hass`, `narrow`, `route`, `panel`), lifecycle and narrow-screen sidebar responsibility; page updated 2026-12-04.
- [Theming and design tokens](https://contributors.home-assistant.io/frontend/architecture/theming/) — semantic `--ha-*` tokens, legacy compatibility, theme propagation and RTL; page updated 2026-11-03.
- [Frontend component updates in 2026.11](https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/) — background migration, component removals and typography.
- [Frontend component updates in 2026.12](https://contributors.home-assistant.io/blog/2026/11/25/frontend-component-updates-2026.12/) — further component migrations; targeted comparison still pending.
- [Dialog design](https://contributors.home-assistant.io/design/components/dialog/) — geometry, scrolling, responsive, focus, draft and motion semantics.
- [Accessibility foundations](https://contributors.home-assistant.io/design/foundations/accessibility/) — WCAG 2.2, focus/keyboard, names, targets, contrast and motion.
- [Typography](https://contributors.home-assistant.io/design/foundations/typography/) and [Spacing](https://contributors.home-assistant.io/design/foundations/spacing/) — tokenised scales.
- [Routing and panels](https://contributors.home-assistant.io/frontend/architecture/routing-and-panels/) — built-in routes and contrast with documented custom-panel API; internal navigation helpers must not be presumed public.
- [Frontend 20261125.4 tagged source](https://github.com/home-assistant/frontend/tree/20261125.4) — exact frontend version recorded as pinned by Core 2026.12.0 in project docs. Confirm any future version changes from Core dependency metadata.

## DOC-001 preservation requirements

This audit belongs in the **permanent documentation** and is not superseded by temporary `.agent` records. The planned reorganisation should introduce a human-usable `docs/README.md`, a single frontend architecture entry, and thematic document navigation; move architecture/ADR files only after checking inbound relative links from README, AGENTS, `.agent`, scripts/workflows, docs and external references. The existing documentation-first cold start and status/traceability navigation must keep working. No actual file moves have been made.

## Pending gates and handoff

1. Finish reading all applicable official design, custom-panel, accessibility and component pages; distinguish rules from examples or internal conventions.
2. Record code-level findings, severity, applicability and evidence for each HAUI row; verify token availability in the exact supported frontend and user-theme compatibility.
3. Integrate approved requirements into permanent `AGENTS.md` / architecture / traceability / DOC-001 with all references checked, as a separate documentation-only increment and an expressly authorised publication.
4. Scope fixes for Codex in one cohesive code increment. Protect backend, persistence, EN/ES, RTL, focus behaviour and 65,000-byte cap.
5. **Only then** request owner full validation and isolated-lab visual/functional acceptance, without conflating prior SHA results with the new candidate.

**Evidence boundary:** GitHub remote tip/15-file delta verified; static code/docs inspected; Codex reports synthetic success (not independently rerun). No production action, full test, real HA, E2E, screenshot, release, branch mutation or CI action by the auditor. The currently published candidate awaits owner full and lab acceptance.


## Revision 2 — recovered approved requirements and independent static checks

The owner recovered the prior conversation's approved policy and ordering. The following requirements are distinct from the original audit rows (renamed HAUI-AUD-001–010 in this draft). These identifiers were integrated at a0db48c. The historical review below describes pre-publication evidence and grants no operational authority.

| Requirement | Approved intent | Existing authority / gap |
| --- | --- | --- |
| HAUI-REQ-001 | Audit all applicable official custom-panel guidance | AGENTS.md requires official docs and tagged source; exhaustive inventory open |
| HAUI-REQ-002 | Follow applicable guidance; justify exceptions | QUALITY.md and Native Home Assistant UX; explicit exception register needed |
| HAUI-REQ-003 | Prefer supported public components | AGENTS.md Native Home Assistant UX already requires public contract and supported-series availability |
| HAUI-REQ-004 | Inherit design tokens and theme variables | Existing theme conventions; modern token gap AUD-004 |
| HAUI-REQ-005 | Centralize owned styles and compatibility fallbacks | DRY/KISS already required; concrete frontend policy pending |
| HAUI-REQ-006 | Avoid private components and internal Shadow DOM | Existing public-contract rule; explicit boundary and evidence needed |
| HAUI-REQ-007 | Review stable and beta frontend changes | COMP-001 and COMPATIBILITY.md are existing entry points; frontend-specific review pending |
| HAUI-REQ-008 | Test visual adaptation, themes, accessibility and RTL | QUALITY.md already requires WCAG 2.2 AA and manual/automated evidence; extend existing fixtures |
| HAUI-REQ-009 | Trace guidance to implementation and evidence | TRACEABILITY.md maps UX-001/002/050/053/055, but no HAUI rows |
| HAUI-REQ-010 | Make criteria mandatory for humans and agents | Extend existing Native Home Assistant UX section; canonical policy in permanent docs |

## Static evidence rechecked at the exact baseline

Source: [panel.ts](https://github.com/jpg-homeassistant/ha-battery-manager/blob/2c7429565c808183fa99c1bd5c78db92425a783e/frontend/src/panel.ts), [AGENTS.md](https://github.com/jpg-homeassistant/ha-battery-manager/blob/2c7429565c808183fa99c1bd5c78db92425a783e/AGENTS.md), [TRACEABILITY.md](https://github.com/jpg-homeassistant/ha-battery-manager/blob/2c7429565c808183fa99c1bd5c78db92425a783e/docs/TRACEABILITY.md), [QUALITY.md](https://github.com/jpg-homeassistant/ha-battery-manager/blob/2c7429565c808183fa99c1bd5c78db92425a783e/docs/QUALITY.md), [.agent/HANDOVER.md](https://github.com/jpg-homeassistant/ha-battery-manager/blob/2c7429565c808183fa99c1bd5c78db92425a783e/.agent/HANDOVER.md).

| Audit row | Exact evidence | Disposition / acceptance target |
| --- | --- | --- |
| AUD-003 | panel.ts:144,162,234 | Remove opaque host background; evaluate toolbar and table tokens; test image/gradient themes and sticky surfaces |
| AUD-005 | panel.ts:146,160 | Verify HA theme versus OS preference; visible unobscured focus and contrast |
| AUD-006 | panel.ts:274–285,660,1129,1211 | Review all three dialog variants, focus, draft safety, sizing and scroll behavior |
| AUD-007 | panel.ts:169,1424 | Verify multiple group disclosures, pagination and sort announcements; no reproduced defect yet |
| AUD-001 | panel.ts:344–350 | Lifecycle hooks exist; inspect cleanup, reconnect and narrow sidebar contract before marking compliant |
| AUD-010 | TRACEABILITY.md; AGENTS.md; QUALITY.md | Reuse existing authority; handover incorrectly describes published candidate as local; correct only in authorized documentation increment |

## Expanded official-source inventory and review queue

The official [component index](https://contributors.home-assistant.io/design/components/), [foundations index](https://contributors.home-assistant.io/design/foundations/), [custom panel contract](https://contributors.home-assistant.io/frontend/custom-ui/panel/) and [theming architecture](https://contributors.home-assistant.io/frontend/architecture/theming/) were reopened on 2026-12-07. Index discovery is not individual specification review. The rows below are pending applicability and code-level checks, not confirmed defects.

| Audit ID | Official area (navigate from the indexes above) | Panel target / evidence to collect |
| --- | --- | --- |
| HAUI-AUD-011 | Color, typography, spacing, layout, motion | Token mapping at exact frontend tag, semantic battery colors, responsive and reduced motion |
| HAUI-AUD-012 | Button, dropdown, progress button | Toolbar, view popover, actions, busy/disabled states, keyboard |
| HAUI-AUD-013 | Select box, switch, text input, textarea, slider, color picker | Inventory filters, preferences, search and edit controls; justify unused controls as N/A after inventory |
| HAUI-AUD-014 | Area/device/entity pickers, form, selector | Existing selection workflows, permissions, labels and validation; no new feature scope |
| HAUI-AUD-015 | Adaptive dialog, dialog, alert, spinner, tooltip, tip | Detail/filter/presentation dialogs, status feedback, focus and touch |
| HAUI-AUD-016 | Badge, label badge, state icon, bar, gauge, select menu, controls, control scrubber | Battery indicators and filter counts; distinguish binary, unknown and percentage; justify irrelevant controls |
| HAUI-AUD-017 | Expansion panel, faded, list, marquee text | Group disclosure, long names, table/list semantics and overflow |
| HAUI-AUD-018 | Forms and validation, loading, empty states, errors/messages, confirmations/undo | Drafts, failures, retry, empty inventory versus no matches; preserve current semantics |
| HAUI-AUD-019 | UI text: buttons/labels, messages, remove/delete/add/create | EN/ES terminology, action clarity and accessible names |
| HAUI-AUD-020 | Dashboard cards, More Info | Compare relevant entity/area/tile cards and detail patterns; dashboard-only contracts not presumed applicable |
| HAUI-AUD-021 | Frontend architecture: components/Lit, hass, data layer, translations, routing | Lifecycle, update cost, user language, navigation, public/private boundary |
| HAUI-AUD-022 | Frontend development and migration guidance | Supported-series/browser matrix, dependency and bundle budget, existing compatibility infrastructure |

## Next safe action and publication boundary

1. Read STATUS, ROADMAP, PLAN, specification, compatibility, architecture and relevant ADRs/tests using AGENTS.md progressive reading. Verify current remote tip again before any publication.
2. Finish individual official-page and tagged-source review for AUD-001–022, recording applicability, source revision, exact code evidence and justified exceptions. Do not equate an index review with exhaustive compliance.
3. Prepare documentation-only changes: canonical approved requirements, traceability links, frontend policy, corrected handover and DOC-001 link inventory. Preserve existing UX and quality requirements. Proposed file locations and namespaces are not yet final.
4. Obtain exact-candidate publication authorization; no remote write has occurred in this revision. Code fixes go to Codex only after audit and documentation scope are agreed. Owner full WSL2 and real HA acceptance remain deferred.

Revision 2 evidence boundary: selected repository files and official indexes rechecked; no independent execution, no complete tagged-token inventory, no exhaustive component review, no link-move validation, no local Git state claim. Original audit retained above; no repository changes or tests performed.

## Revision 3 — individual contract and dialog review (2026-12-07)

Status: targeted static review, not exhaustive. Previous revisions retained for provenance. Source baseline unchanged; live branch tip not rechecked in this revision.

| Source (page revision) | Audit rows | Additional evidence and disposition |
| --- | --- | --- |
| [Custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/) (2026-12-04) | AUD-001, 008, 021 | panel.py serves local assets via async_register_static_paths and registers the panel with async_register_panel, stable route, local module and translated server-language title. Static registration aligns with documented integration approach. Verify removal in __init__.py, narrow sidebar access, safe-area handling and browser navigation. Route/panel inputs need not be consumed if no subroutes/config are needed; verify applicability. |
| [Theming](https://contributors.home-assistant.io/frontend/architecture/theming/) (2026-11-03) | AUD-003–005, 011 | Modern semantic tokens coexist with user-overridable legacy variables. Preserve legacy theme behavior; use semantic rather than palette colors. Verify actual availability in supported tagged frontend and inheritance before implementation. Do not import internal theme application helpers merely because documentation describes them. |
| [Dialog](https://contributors.home-assistant.io/design/components/dialog/) (2026-10-12) | AUD-006, 015, 018 | Standard dialog geometry differs from current panel. Published design guidance and implementation default width differ (560 vs 580px); use the tagged implementation and documented tokens as reference, not an arbitrary new size. Native modal semantics are appropriate. Guarded dismissal, focus, scroll, reduced motion and responsive variants need individual verification. Documented ha-dialog attributes do not alone establish third-party API stability. |

### Lifecycle evidence (panel.ts:344–389)

Connection hook subscribes when hass exists; disconnection stops subscription, clears debounce and saved timers, hides name tip and clears connection. stop increments generation and requests unsubscribe. shouldUpdate suppresses hass-only updates except connection, language, admin or user changes; updated reloads messages and resets user-specific state on identity change. Favorable static evidence for lifecycle and resource use. Review async subscription races and reconnect, and verify that theme changes propagate through inherited CSS without needing a Lit render. No leak or theme failure established.

### Dialog behavior evidence

- panel.ts:570–585: translated icon labels, heading and close action; close blocked while saving.
- panel.ts:660–696: filter dialog uses a form, numeric bounds, draft reset and explicit Cancel/Apply. Reset is a draft operation, not a third completion action; retain semantics while reviewing placement. No cancel guard visible on this dialog; dirty Escape dismissal is a static risk relative to upstream guidance. Verify draft loss and decide whether explicit cancellation semantics justify an exception. Do not change applied filters on dismissal.
- panel.ts:700: native showModal provides modal semantics; actual focus entry/return and background scrolling remain unverified.
- panel.ts:1129–1144: detail dialog intercepts cancel while saving or configuring and delegates to existing editing/confirmation logic. Inspect leaveSettings and confirmation paths before concluding guarded dismissal is complete. Do not regress save gating or partial-failure recovery.
- panel.ts:1211–1229: presentation dialog requires separate review; do not assume it has the same draft semantics as filters or editor.

### Next review targets

Complete tagged token inventory, inspect narrow sidebar and safe areas, inspect subscription completion and dialog helper paths, then individual component/pattern pages AUD-012–020. No tests, local repository commands, CI, lab or GitHub writes performed. No new requirements approved; existing provisional namespaces unchanged.


## Revision 4 — user theme compatibility (2026-12-07)

Owner direction: maximise automatic adaptation to officially supported custom HA themes and designs. This elaborates REQ-004 and AUD-003–005, 009 and 011; no new namespace or independent feature scope is necessary. Dashboard templates, Jinja and third-party CSS injection are distinct mechanisms; support is not assumed for a custom panel.

### Official source review

- [Frontend theme configuration](https://www.home-assistant.io/integrations/frontend/#defining-themes): documented primary/accent colors, per-user selection, mode-specific overrides and optional panel/toolbar/table backgrounds. Other theme variables may change between releases.
- [Publish a theme](https://contributors.home-assistant.io/marketplace/guides/themes/): classic and semantic token layers coexist; custom palettes may require explicit overrides; test against betas.
- [Theme variables](https://contributors.home-assistant.io/marketplace/reference/theme-variables/): generated reference from dev revision afcf7d4e08, not proof of availability in supported stable tags.
- [Theming and design tokens](https://contributors.home-assistant.io/frontend/architecture/theming/): inherited CSS properties and mode-specific themes; internal theme application helper is not established as public API.
- [Coding guidelines](https://contributors.home-assistant.io/frontend/development/guidelines/): scoped styles, tokens, logical layout, interaction states and reduced-motion-aware durations.

### Implementation and acceptance mapping

| Area | Baseline evidence (panel.ts) | Required outcome / pending verification |
| --- | --- | --- |
| Panel background | 144: primary-background-color host fill | Remove obscuring host fill; verify inherited image, gradient and solid background. |
| Toolbar/table | 162, 234: traditional background variables | Use supported optional toolbar/table tokens with appropriate existing fallbacks; verify sticky content contrast and scrolling. |
| Native controls | 146: color-scheme light dark | Verify HA mode differing from OS mode; prefer inherited scheme if supported by exact tag. |
| Focus | 160: currentColor outline | Verify theme-aware focus and contrast, including forced colors. |
| Buttons/cards/dialogs | 153, 158, 168, 188, 265, 270: classic theme colors | Preserve classic theme overrides; assess semantic tokens by purpose and exact tag; verify disabled, hover, active and focus states. |
| Typography/geometry/motion | AUD-004, 006, 011 | Inherit supported tokens; do not promise arbitrary third-party styling. |
| Dynamic theme changes | 358–365: hass-only update suppression | CSS inheritance should not require rerender; verify actual live change and no stale JS-derived styles. |

### Proposed acceptance scenarios (not executed)

1. Default light and dark; HA-selected mode opposite OS mode.
2. Legacy custom theme overriding primary/accent/text/card colors without modern palette overrides.
3. Modern custom theme with semantic tokens and mode-specific values; optional toolbar/table backgrounds absent and present.
4. Panel image or gradient, transparent and translucent surfaces; verify sticky header, grouped table, dialog and control legibility.
5. Live theme and mode switch without panel reload; two users with distinct theme preferences; no additional persisted integration theme settings.
6. RTL, keyboard, 320 CSS px reflow, reduced motion and forced colors with representative custom themes. Reuse existing fixtures and owner lab; no new schedule or dependencies authorized.

Do not require every arbitrary theme to meet contrast if its own supplied values violate accessibility; distinguish integration regressions from theme defects. Do not copy upstream palettes or invoke private DOM/theme helpers. Preserve 65,000 B raw cap. Exact stable token availability and full component audit remain open. No repository reads beyond previously recorded evidence in this revision; remote HEAD not rechecked. No tests, installation, lab access or repository writes. Source review date 2026-12-07; exact stable-tag verification pending.

## Revision 5 — action and input controls (2026-12-07)

Remote branch feature/initial-integration rechecked via GitHub: HEAD remains 2c7429565c808183fa99c1bd5c78db92425a783e. Source panel.ts reread at that SHA. Static review only. The following official design pages were read on 2026-12-07; each reports an October 12, 2026 update. Their component attributes and styling hooks are candidates, not proof of supported custom-panel runtime contracts.

| Source / audit row | Baseline evidence | Disposition and proposed acceptance |
| --- | --- | --- |
| [Button](https://contributors.home-assistant.io/design/components/button/) / AUD-012 | panel.ts:152–160, 167–168, 253–255, 265: shared rectangular controls, primary class, generic disabled and focus styles | Confirmed geometry and style architecture divergence. Separate action hierarchy from input styles; evaluate component-specific height/radius hooks, semantic state colors and focus token against tagged releases. Secondary dismissal must remain visually subordinate; preserve accessible names, disabled and busy behavior, keyboard activation, and project touch-target requirements. |
| [Switch](https://contributors.home-assistant.io/design/components/switch/) / AUD-013 | 1082–1083, 1213–1218: native checkbox with switch role; presentation changes applied through setPreferences; 644, 932: ordinary selection checkboxes | Favorable semantic distinction. Verify inheritance draft is visibly subject to save; assess switch geometry hooks and logical RTL movement. Preserve label association, advanced help, keyboard and disabled semantics. Do not replace multi-selection checkboxes with switches. |
| [Select box](https://contributors.home-assistant.io/design/components/select-box/) / AUD-013 | 1028, 1158, 1377, 1382: native select for mode, assignment, grouping and sorting | The documented card-based choice component is not a generic dropdown replacement. Retain compact selects for straightforward choices; review whether mode options need explanation, without expanding scope. Verify labels, keyboard, long localized values and disabled options. |
| [Text input](https://contributors.home-assistant.io/design/components/input/) / AUD-013, 018 | 152–155 shared geometry; 247–252 search styling; 635, 668, 964, 1040, 1076, 1095, 1166, 1369 input sites | Confirmed lack of distinct form/search styling in shared base. Evaluate outlined search versus form fields; retain native labels, bounds, maxlength, clear action and focus. Review localized validation feedback, required indicators and units outside numeric values. Preserve draft and submission semantics. |

### Theme adaptation candidates

Button: --ha-button-height, --ha-button-border-radius; switch: --ha-switch-size, --ha-switch-width, --ha-switch-thumb-size; input: --ha-color-form-background and associated state tokens. These names are documented, but their availability, inheritance and fallback order across supported tagged releases remain unverified. Prefer central reusable CSS and existing native semantics if supported runtime components cannot be established. Do not add a component library or copy upstream implementation. Preserve classic theme overrides and 65,000 B raw cap. Measure actual bundle impact before acceptance.

### Remaining gates

AUD-012 dropdown and progress button; AUD-013 remaining controls/applicability; AUD-014–020 detailed review; exact tagged token and component availability; navigation and lifecycle; DOC-001 link inventory and consolidation. No new requirement identifiers or approved scope changes. No tests, installation, lab access, repository writes or local Git state checks. This revision appends evidence to v4 without changing prior text; not a completed audit.

## Revision 6 — inventory, grouping and battery status (2026-12-07)

Static review of panel.ts at baseline 2c7429565c808183fa99c1bd5c78db92425a783e. Remote HEAD was not independently rechecked in this revision.

| Official reference | Baseline evidence | Disposition / acceptance |
| --- | --- | --- |
| [List](https://contributors.home-assistant.io/design/components/list/) | 1232–1241, 1416–1436: native table, row header buttons, sortable column headers | Favorable native semantics. The official page describes migration from legacy Material lists to the new list/item family. Do not introduce legacy MDC dependencies or assume the new components are public custom-panel APIs. Evaluate row geometry and focus hooks against supported tags. Retain table semantics rather than converting to listbox. |
| [To-do list card](https://contributors.home-assistant.io/design/dashboards/todo-list-card/) | 169, 1411–1435: card sections and independent tbody groups with details/summary | Native grouping reference, not a required component. CSS :has selector is scoped to each tbody; no cross-group defect established statically. Verify multiple groups, disclosure state on updates and pagination, keyboard and screen-reader group context. Preserve existing server-authorized totals and pagination. |
| [Badge](https://contributors.home-assistant.io/design/components/badge/) | 654–657, 1396–1409, 1414, 1432: count badges and removable filter buttons | Keep counts informational and filter removal interactive. Do not treat all pills as dashboard badges. Verify localized names, focus restoration, contrast and theme-aware surfaces. |
| [State icon](https://contributors.home-assistant.io/design/components/state-icon/) | 256–258, 542–567, 1263–1286: status colors, localized percentages, battery glyphs and text | HA battery sensors have special level-based coloring. Inspect tagged state-color implementation and supported theme hooks before adoption. Do not equate aggregate maintenance status with a single HA entity state. Preserve zero, binary low, unknown, unavailable and partial availability; no invented percentage or threshold change. |
| [Color](https://contributors.home-assistant.io/design/foundations/color/) | 256–258: warning/error/success classic theme variables | Prefer purpose-specific semantic tokens where supported, retain legacy theme customization. Do not use raw palette steps. Verify color plus text/icon and contrast in custom themes. |

### Candidate hooks and remaining checks

New list family documents --ha-row-item-min-height, --ha-row-item-padding-block, --ha-row-item-padding-inline, --ha-row-item-gap, --ha-list-item-focus-background and --ha-list-item-active-background. Badge documentation describes card background, border and shadow hooks. These are candidates only; availability and inheritance in exact supported tags remain unverified. Preserve dense presentation preference and touch targets. Dashboard badge geometry is not automatically applicable to compact group counts.

Table header aria-sort is emitted on every column (1424–1425); review whether only the currently sorted column should carry the attribute. Group disclosure controls are in a header row and hide sibling rows through CSS, not DOM descendants; verify accessible group association and hidden-row focus. Row click delegation (1416–1421) excludes interactive descendants and selected text; verify keyboard equivalence through the device button. Card preview is noninteractive while inventory card is a button (1284–1286); preserve this distinction.

Summary uses role=status (1392–1395) for loading, failure, offline and empty states. Review live announcement frequency and alert applicability separately. No new UI features or thresholds approved. No tests, installation, lab access, repository writes or local Git state checks. Remaining gates: tagged token/API inventory, remaining feedback and interaction patterns, navigation and lifecycle, DOC-001. This revision appends to v5 and does not establish completed compliance.


## Revision 7 — navigation, feedback and durable source register (2026-12-07)

Static review at the existing baseline; panel.ts lines 1289–1395 reread through GitHub. Remote tip not rechecked in this revision.

| Reference | Evidence | Disposition |
| --- | --- | --- |
| [Custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/) — What a panel gets | panel.ts:1353–1355 narrow header links to / | Confirmed divergence from documented narrow-screen sidebar access responsibility. A home link is not a sidebar toggle. Determine supported host mechanism at exact tags; if none, document limitation and seek owner decision. Do not assume internal events are public. Default host safe-area handling remains preferable unless evidence requires otherwise. |
| [Routing and panels](https://contributors.home-assistant.io/frontend/architecture/routing-and-panels/) — Navigate | narrow home link; existing dialog draft protection | Internal navigate helper is not established as public. Verify browser back/forward and unsaved draft behavior without adding private imports. |
| [Tooltip](https://contributors.home-assistant.io/design/components/tooltip/) — Behavior, Specs, Accessibility | panel.ts:1289–1320, 1350–1352, 1442: immediate show, 140ms delayed hide, keyboard focus, Escape, manual popover aria-hidden | Geometry and hover timing divergence (official 350ms show / 150ms hide). Verify outside dismissal, viewport changes, focus and touch alternatives; essential device disambiguation must not depend on hover. Candidate hooks: --ha-tooltip-background-color, --ha-tooltip-text-color, --ha-tooltip-border-radius. Preserve accessible device name. |
| [Dropdown](https://contributors.home-assistant.io/design/components/dropdown/) | panel.ts:1357–1362 native popover with pressed view buttons | Reference identified; detailed behavior review pending. Verify focus return, Escape, selected state, keyboard navigation and RTL placement; no unsupported menu role or private component import. |
| [Alert](https://contributors.home-assistant.io/design/components/alert/) | panel.ts:1324–1328 translation error and retry; 1392–1395 status summary | Reference identified; detailed comparison pending. Distinguish actionable errors from routine status announcements; preserve localized retry and existing recovery. |
| [Spinner](https://contributors.home-assistant.io/design/components/spinner/) | panel.ts:1328 native progress; 1392–1395 loading text | Reference identified; detailed comparison pending. Verify accessible loading feedback and reduced motion. |
| [Progress button](https://contributors.home-assistant.io/design/components/progress-button/) | existing saving state and guarded details dialog | Reference identified; detailed comparison pending. Preserve duplicate-submit protection, partial failure recovery and draft semantics. |

### Durable source register policy (owner requested)

Maintain a single canonical reference index in the permanent frontend documentation during DOC-001. Each source record should contain URL, relevant section, consultation date, upstream revision/date when available, applicable requirement/audit IDs, exact supported Core/frontend tag and source permalink when verified, and impact/disposition. Unknown metadata stays explicitly pending. Living documentation is not a version pin. On each supported stable/beta review, compare relevant release notes and tagged implementation, record changed guidance, affected requirements, migration and evidence; reuse existing compatibility process. Do not create a new scheduled workflow. Preserve historical URLs and replacement links if documentation moves. The following index deduplicates all upstream URLs recorded so far; earlier sections retain their original evidence and dates. Entries carried forward were not independently revalidated in revision 7. Exact tag verification remains pending.

See the [official source register](#official-source-register).

Source IDs are provisional navigation aids, not new requirements. No repository changes, tests, installation or lab access. Remaining gates: detailed feedback/pattern review, exact tagged API/token availability, full applicability inventory and DOC-001 link verification.

## Revision 8 — feedback and dropdown behavior (2026-12-07)

HAUI-SRC-027–030 reopened on 2026-12-07; Behavior, Specs, Guidelines and Accessibility reviewed. Spinner page reports last update 2026-10-12; other revision dates not checked. Baseline evidence carried forward from earlier inspected excerpts, not a fresh repository read.

| Source | Baseline evidence | Disposition and acceptance criteria |
| --- | --- | --- |
| [Dropdown](https://contributors.home-assistant.io/design/components/dropdown/#behavior) (027) | panel.ts:165–166, 1357–1362: fixed inset popover and pressed view buttons | Static positioning/style divergence; runtime behavior unverified. Check anchor placement, viewport collision, RTL, selected state, Escape/outside dismissal, focus return and arrow navigation. Keep native button semantics unless full menu keyboard contract implemented. Candidate hooks: --ha-dropdown-font-size, --ha-color-focus, --ha-box-shadow-m. |
| [Alert](https://contributors.home-assistant.io/design/components/alert/#guidelines) (028) | panel.ts:1324–1328 translation error and retry; 1392–1395 shared summary | Distinguish actionable errors from routine status. Preserve retry, localized recovery guidance, semantic color plus text and appropriate announcements. Avoid assertive alerts for routine inventory updates. Candidate hooks: --ha-alert-padding, --ha-alert-icon-size, --ha-border-radius-sm; classic semantic colors remain relevant. |
| [Spinner](https://contributors.home-assistant.io/design/components/spinner/#accessibility) (029) | panel.ts:1328 named indeterminate progress; 1392–1395 loading text | Visual equivalence unverified. Place feedback near pending content and replace it on failure. Candidate hooks: --ha-spinner-size, --ha-spinner-indicator-color, --ha-spinner-divider-color. Upstream explicitly notes no reduced-motion override; preserve project reduced-motion requirement. |
| [Progress button](https://contributors.home-assistant.io/design/components/progress-button/#behavior) (030) | panel.ts:584–585, 1129–1144 saving guard, aria-busy, inert body | Partial static evidence. Preserve duplicate-submit protection for pointer and keyboard, accessible action name, local busy feedback, readable failure and draft recovery. Do not require transient result animation if dialog closes on success. Inspect full save path before classifying divergence. Semantic success/danger fill tokens require tagged verification. |

Next source inventory: official design navigation includes Patterns (Forms and validation, Loading, Empty states, Errors and messages, Confirmations and undo), Foundations (Layout, Motion) and UI text (Buttons and labels, Messages, Remove/delete/add/create). Identified, not individually audited; follow links from https://contributors.home-assistant.io/design/ and register exact URLs after opening.

No new requirements, dependencies, tests, repository writes or lab access. Remote HEAD and local workspace not rechecked. Tagged API/token availability remains pending. Preserve 65,000-byte cap and stronger project accessibility requirements even where upstream examples use smaller targets or continuous animation.


## Revision 9 — accessibility and form patterns (2026-12-07)

Reopened the exact revision 8 artifact and official design index. Existing baseline code evidence is carried forward, not freshly fetched. The following additions are acceptance criteria, not runtime verification.

See the [official source register](#official-source-register).

HAUI-SRC-006 reopened 2026-12-07: accessibility guidance distinguishes WCAG requirements from current frontend implementation. Preserve project WCAG 2.2 AA requirements, 4.5:1 normal text, 3:1 large text and essential control graphics, non-color status cues, keyboard access, visible unobscured focus, accessible names and status announcements. Test representative custom themes, including backgrounds and contrast; arbitrary user theme values cannot be guaranteed accessible. No compliance claim without runtime and manual evidence.

HAUI-AUD-018 / HAUI-REQ-008: Forms guidance (SRC-032, Labels and helper text, Required and optional, Validation, Forms in dialogs) calls for persistent labels, explicit required markers, contextual errors and first-invalid-field focus. Baseline panel.ts:668–674, 1040, 1076–1083, 1166: native labeled fields and some required attributes; required marker and localized error behavior need full inspection. Preserve native constraint validation where appropriate, verify accessible error association and keyboard focus. Do not infer public support for ha-form from design guidance. Password-specific guidance is not applicable to currently inspected battery fields.

Dirty filter drafts: panel.ts:660–696 has no explicit cancel-event guard, unlike details dialog at 1129–1136. Upstream form guidance recommends protecting changed dialog input against Escape/outside dismissal. Classify as static pattern divergence, not confirmed data-loss defect; determine whether intentional discard of unapplied filters is an acceptable documented exception. Preserve Apply/Cancel semantics and avoid introducing persistence changes or unnecessary confirmations.

Remaining: detailed pattern/layout/motion/UI text review, exact supported-version contract and token inventory, canonical findings and DOC-001. No repository writes, tests, local workspace access or remote HEAD recheck. Progress percentages in conversation are qualitative estimates, not measured coverage.


## Revision 10 — layout, motion, empty states and confirmations (2026-12-07)

Reopened SRC-033–036 and inspected substantive guidance. Source metadata supersedes the pending-review entries in revision 9; historical entries retained.

| Source | Upstream last update | Review and disposition |
| --- | --- | --- |
| HAUI-SRC-033 [Empty states](https://contributors.home-assistant.io/design/patterns/empty-states/) | 2026-10-12 | Distinguish initial empty inventory from filtered/search no results, and from loading or failure. Existing panel.ts:1392–1395 distinguishes these conditions in a status paragraph. Preserve distinctions; consider centered heading, explanatory text and relevant recovery action. Candidate --ha-empty-state-icon-size; ha-empty-state public contract unverified. |
| HAUI-SRC-034 [Confirmations and undo](https://contributors.home-assistant.io/design/patterns/confirmations/) | 2026-10-12 | Confirm irreversible actions and protect dirty drafts; use explicit action labels and safe initial focus for destructive operations. Undo is applicable only where reliable reversal exists; do not introduce backend undo or change persistence in visual increment. Existing panel.ts:1129–1144 and 1188–1191 provide partial dirty-state evidence; filters 660–696 need disposition as in revision 9. Internal dialog helpers and dirty-state mixins are references, not public contracts. |
| HAUI-SRC-035 [Layout](https://contributors.home-assistant.io/design/foundations/layout/) | 2026-11-03; upstream source verification 2026-11-02 | Candidate --ha-content-width-narrow (720px), --ha-content-width-wide (1280px), --ha-content-gutter (16px). Propose wide card grid and full-width inventory table; not a universal mandate for custom panels. Guide excludes breakpoints, dialogs and dashboards. Verify safe areas independently because custom panel does not necessarily inherit hass-subpage behavior. Test 320px reflow, RTL, zoom, long names and wide inventory. |
| HAUI-SRC-036 [Motion](https://contributors.home-assistant.io/design/foundations/motion/) | 2026-10-12 | Candidate --ha-animation-duration-{instant,fast,normal,slow,none}: 75/150/250/350/1ms. Upstream globals reduce durations to 1ms for reduced motion; looping animations need explicit handling. Do not import internal Lit context or view-transition helper without public contract. No new animation required solely for imitation. |

Evidence boundary: exact revision 9 reopened, official pages reviewed; baseline code evidence carried forward from prior excerpts, no new repository read or remote HEAD check. Layout and motion recommendations remain proposed until tagged availability and current CSS are checked. No runtime tests, repository changes or Codex work. Remaining gates: loading/errors/UI text pages, exact supported-version contracts and token inventory, applicability closure, canonical findings and DOC-001.


## Revision 11 — view preservation and feedback/text patterns (2026-12-07)

Owner explicitly reaffirmed that both list/table and card views must remain selectable. This is a non-regression acceptance constraint, not a new feature. Baseline evidence carried forward: panel.ts:1357–1362 view popover and setPreferences; 1411–1436 card/table branches; 1377–1389 grouping and sorting controls. Preserve persisted view choice, existing shared grouping and filters, per-view sorting, configurable fields/columns, pagination and detail access. Do not change preference schema or defaults solely for visual alignment. Proposed content widths in revision 10 are not mandatory or approved; both views must remain usable at supported viewport sizes. Test switching both ways, reload, user isolation, theme change, RTL and keyboard focus; no runtime claim.

See the [official source register](#official-source-register).

Evidence boundary: exact revision 10 reopened and preserved; official pattern pages and UI text overview retrieved, not all subsections or source revision dates verified. Baseline code references carried forward. No fresh HEAD check, repository writes, tests or Codex execution. Remaining: detailed UI text and feedback subsections, applicability closure, exact supported-version token/API inventory, canonical findings and DOC-001.


## Revision 12 — exact frontend source verification (2026-12-07)

Read baseline docs/COMPATIBILITY.md, docs/STATUS.md and integration manifest at 2c7429565c808183fa99c1bd5c78db92425a783e. Declared Marketplace minimum is Core 2026.12.0; latest three monthly stable series form the intended validation window, not a declaration of install support. Technical floor remains unestablished; exact 2026.10.4 fixture pending. No change to policy authorized.

- Core pin: https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/frontend/manifest.json — retrieved via GitHub, requirement home-assistant-frontend==20261125.4.
- Frontend tag tree resolved via GitHub API to 088640642c8c27ea762641867c4ce07c1d01d5bd. Exact source references below; source presence is not runtime inheritance or public API certification.

| Exact source (consulted 2026-12-07) | Verified declarations / behavior | Disposition |
| --- | --- | --- |
| [core.globals.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/resources/theme/core.globals.ts) | --ha-space-1 through -20 (4px increments); --ha-border-radius-sm/md/lg/xl/2xl/3xl (4/8/12/16/20/24px), pill and circle; content widths 720/1280px, gutter space-4; animation durations none/instant/fast/normal/slow 1/75/150/250/350ms, reduced-motion declarations 1ms | Verified source presence at minimum; check inheritance and earlier series. Use actual suffixes, not invented radius-l. |
| [typography.globals.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/resources/theme/typography.globals.ts) | --ha-font-size-scale; --ha-font-size-xs/s/m/l/xl/2xl/3xl/4xl/5xl; body/heading/code/longform families and body/heading/action weights | Prefer inheritance and scalable typography; verify legacy theme overrides. |
| [semantic.globals.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/resources/theme/color/semantic.globals.ts) | --ha-color-focus resolves to --ha-color-neutral-60 | Candidate for focus; contrast and theme overrides unverified. |
| [ha-menu-button.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-menu-button.ts) | Native control consumes narrow viewport context, considers always_hidden sidebar preference and fires hass-toggle-menu | Internal implementation evidence only; public custom-panel contract still needs confirmation. Do not import internal contexts or assume event stability. |
| [ha-panel-custom.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/panels/custom/ha-panel-custom.ts) | narrow property and forwarding; safe-inset handling comments | Inspect full wrapper and public docs before selecting implementation. |

Next: verify exact earlier Core patch pins and frontend sources, panel/toolbar/table backgrounds, component-specific hooks and public sidebar contract. The first guessed upstream ha-style.ts path returned 404; resolved actual paths using tag tree. No tests, installs, repository writes, local workspace access or fresh remote HEAD check. Both selectable views and existing preferences remain protected.


## Revision 13 — cross-version token sampling (2026-12-07)

Read exact Core manifests via GitHub: [2026.10.4](https://github.com/home-assistant/core/blob/2026.10.4/homeassistant/components/frontend/manifest.json) pins 20260930.5; [2026.11.0](https://github.com/home-assistant/core/blob/2026.11.0/homeassistant/components/frontend/manifest.json) pins 20261028.4; [2026.12.0](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/frontend/manifest.json) pins 20261125.4. These are sampled exact releases, not necessarily latest patches or verified install support.

| Sampled declaration | 20260930.5 | 20261028.4 | 20261125.4 |
| --- | --- | --- | --- |
| --ha-space-4 | 16px | 16px | 16px |
| --ha-border-radius-pill | 9999px | 9999px | 9999px |
| --ha-animation-duration-fast | 150ms / reduced 1ms | same | same |
| --ha-font-size-m | calc(14px * var(--ha-font-size-scale)) | same | same |
| --ha-color-focus | var(--ha-color-neutral-60) | same | same |
| --ha-content-width-wide | not found in core.globals.ts | not found in core.globals.ts | 1280px |

Source paths retrieved for each tag (2026-12-07):
- https://github.com/home-assistant/frontend/blob/20260930.5/src/resources/theme/core.globals.ts
- https://github.com/home-assistant/frontend/blob/20260930.5/src/resources/theme/typography.globals.ts
- https://github.com/home-assistant/frontend/blob/20260930.5/src/resources/theme/color/semantic.globals.ts
- https://github.com/home-assistant/frontend/blob/20260930.5/src/resources/css-variables.ts
- https://github.com/home-assistant/frontend/blob/20261028.4/src/resources/theme/core.globals.ts
- https://github.com/home-assistant/frontend/blob/20261028.4/src/resources/theme/typography.globals.ts
- https://github.com/home-assistant/frontend/blob/20261028.4/src/resources/theme/color/semantic.globals.ts
- https://github.com/home-assistant/frontend/blob/20261028.4/src/resources/css-variables.ts
- https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/core.globals.ts
- https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/typography.globals.ts
- https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/color/semantic.globals.ts
- https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/css-variables.ts

Panel, toolbar and table background declarations were not found by the exact declaration search in these four files. This is not evidence of absence across the frontend; inspect component styles and other theme sources next. Layout width token needs a centralized fallback if earlier series are evaluated. Do not introduce a new compatibility floor or override user theme values. Source presence is not runtime inheritance or public API certification. No fresh branch HEAD check, runtime tests, repository writes or Codex execution. Both views remain selectable.


## Revision 14 — component hooks and safe-area evidence (2026-12-07)

Static inspection via GitHub of frontend tag 20261125.4, previously resolved to 088640642c8c27ea762641867c4ce07c1d01d5bd. The following are component-level CSS hooks, not necessarily global declarations or stable public custom-panel APIs.

| Source (exact revision) | Evidence | Candidate application |
| --- | --- | --- |
| [ha-button.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-button.ts#L27-L109) | --ha-button-height, --ha-button-border-radius; pill radius fallback | Native button styling, preserve action hierarchy and touch targets. |
| [ha-switch.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-switch.ts#L16-L89) | --ha-switch-size 24px, --ha-switch-thumb-size 18px, --ha-switch-width 48px | Switch presentation only, preserve preference semantics. |
| [ha-dialog.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-dialog.ts#L377-L518) | --ha-dialog-width-md 580px, --ha-dialog-width-sm 320px, --ha-dialog-width-lg 1024px; --ha-dialog-surface-background, --ha-dialog-border-radius, --ha-dialog-surface-backdrop-filter, --ha-dialog-scrim-backdrop-filter; safe-area offsets and insets | Candidate native dialog hooks; preserve focus, draft protection, reduced motion and responsive behavior. |
| [ha-data-table.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/data-table/ha-data-table.ts#L1657) | --ha-data-table-background consumed at lines 1657 and 2181 | Candidate table surface and sticky header; inspect fallback chain before implementation. |
| [ha-list-item-base.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/item/ha-list-item-base.ts#L101-L139) | focus radius, width, offset, --ha-list-item-focus-background and --ha-list-item-active-background | Candidate focus and selection styles; local defaults are not necessarily inherited by our panel. |
| [ha-panel-custom.ts](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/panels/custom/ha-panel-custom.ts#L168-L187) | wrapper applies safe-area padding; horizontal content inset accounts for sidebar | Avoid duplicating host padding. Inspect actual runtime layout on mobile before adding insets. |

Additional inspected files: [semantic.globals.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/semantic.globals.ts) and [ha-list-base.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/list/ha-list-base.ts); selected search did not locate relevant hooks there. Panel and toolbar background locations remain open. Earlier frontend tags have not yet been checked for these component-specific hooks. No new public JS API has been established. Both selectable inventory views and existing preferences remain protected. No fresh project HEAD check, runtime tests, repository writes or Codex execution. Next: locate panel/toolbar background consumption, inspect fallback chains and public sidebar contract, then consolidate actionable findings and documentation plan.


## Revision 15 — upgrade resilience and background contracts (2026-12-07)

Owner explicitly reinforced upgrade resilience for the entire integration, not only the panel. Preserve the existing COMP-001 rolling stable/beta strategy and HAUI requirements; do not introduce a parallel scheduler or change the declared minimum. Prefer supported public contracts, inherited documented CSS hooks and standards-based controls. Never equate upstream implementation visibility with a stable public API. Keep compatibility fallbacks centralized, minimal and testable. For backend changes apply the same principle to lifecycle, registry, permissions, storage, WebSocket and actions; this is a cross-cutting acceptance criterion, not a completed backend audit or authorization to change backend scope. No guarantee of compatibility with arbitrary future releases is possible.

### Exact frontend evidence

- [home-assistant-main.ts lines 217–220](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/home-assistant-main.ts#L217-L220): host background uses `background: var(--ha-panel-background, var(--primary-background-color))`. Our opaque host background obscures this surface (AUD-003). Candidate correction: transparent panel host; do not duplicate the host image or gradient.
- [ha-data-table.ts lines 1655–1660](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/data-table/ha-data-table.ts#L1655-L1660): table surface uses `var(--ha-data-table-background, var(--data-table-background-color))`.
- [ha-data-table.ts lines 2179–2183](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/data-table/ha-data-table.ts#L2179-L2183): grouped row uses the same hook with primary-background-color fallback. Assess sticky header legibility independently; do not blindly copy fallback chains.
- [home-assistant-main.ts lines 18–25](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/home-assistant-main.ts#L18-L25) and [listener at line 113](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/home-assistant-main.ts#L113): typed hass-toggle-menu event and host listener exist. This is implementation evidence only, not public-contract confirmation. Do not adopt it solely on this basis.
- Inspected [ha-top-app-bar-fixed.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-top-app-bar-fixed.ts) and [ha-panel-todo.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/todo/ha-panel-todo.ts); exact toolbar-background hook not located in these files. Remains open.

### Upgrade acceptance and triage

For each candidate dependency record contract authority, exact upstream version, fallback behavior, removal risk and regression evidence. A missing optional CSS hook must not break functionality. A missing required public API must be triaged, not silently bypassed (especially authorization). Review release notes and tagged source through existing compatibility process; test declared minimum and selected stable/beta versions as defined in COMP-001. Real frontend validation is distinct from Core fixtures and synthetic browser checks. Preserve both selectable views, persisted preferences, EN/ES and RTL, security and raw JS cap. No repository writes, tests, fresh project HEAD check or Codex execution in this revision. Earlier component hook comparisons and toolbar/public sidebar contract remain open.

## Revision 16 — implementation priorities and documented contracts (2026-12-07)

Reopened official [custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/) (updated 2026-12-04, sections Configuration options, What a panel gets, Share a panel) and [2026.11 component updates](https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/) (published 2026-10-28, Theme backgrounds for every panel). The latter explicitly documents toolbar background with primary-background-color fallback, table background with data-table-background-color fallback, and transparent custom panel host. All three accept CSS background values, not just colors. Toolbar source consumption remains unlocated; documented contract is sufficient to propose a CSS hook, subject to runtime validation. Custom panel documentation specifies hass, narrow, route, panel, handle_safe_area (default false), registration and removal APIs and narrow-screen sidebar responsibility, but does not specify a public sidebar toggle mechanism. Existing hass-toggle-menu implementation evidence is not public-contract proof. Keep this as an explicit unresolved limitation; no private dependency authorized.

### Proposed correction matrix for consolidation (not implementation authorization)

| Priority | Audit references | Candidate change | Acceptance evidence |
| --- | --- | --- | --- |
| P1 | AUD-003 | Transparent host, documented toolbar/table background hooks with minimal fallback | Real HA light/dark, image/gradient theme, sticky header scrolling and contrast |
| P1 | AUD-004/005/011 | Inherit verified typography, spacing, radius and semantic focus tokens; preserve legacy theme behavior | Dynamic theme change, zoom, focus visibility, fallback when token missing |
| P1 | AUD-006/015 | Align native dialog sizing, responsive behavior and theme hooks | Keyboard, Escape, focus return, draft protection, mobile safe areas, reduced motion |
| P1 | AUD-001/008/021 | Preserve documented panel lifecycle and inputs; resolve sidebar public contract or document exception | Real navigation, disconnect/reconnect, narrow and wide layouts; no private API assumption |
| P2 | AUD-012/013/016/017 | Align controls, chips, inventory rows/cards and selection states using verified hooks | Both selectable views, grouping, sorting, filters, preferences, EN/ES and RTL |
| P2 | AUD-018/019 | Align loading, empty, validation and error feedback without changing backend semantics | Existing operations, failure recovery, accessible status, localized labels |
| P1 gate | AUD-007/009/010 | Accessibility, upgrade resilience, traceability and size budget | Existing COMP-001 process, exact SHA evidence, raw JS <=65000 bytes, no new private dependencies |

Priorities are proposed sequencing, not newly verified defects. Reuse earlier static code evidence; no new project source reads or HEAD verification in this revision. Preserve backend behavior, security, persisted settings and both views. Do not introduce a new theme engine or compatibility workflow. Existing documentation remains historical until an authorized docs-only increment reconciles STATUS/HANDOVER, requirements and traceability. Next: review remaining canonical project docs and prepare concrete DOC-001 change set, then finalize scoped Codex handoff. No tests, installs, repository writes or Codex execution.

## Revision 17 — DOC-001 consolidation plan (2026-12-07)

Remote branch feature/initial-integration rechecked via GitHub: HEAD remains 2c7429565c808183fa99c1bd5c78db92425a783e. Read selected sections of ROADMAP.md, ARCHITECTURE.md, SPECIFICATION.md and .agent/PLAN.md at that exact SHA. docs/README.md returned 404. Architecture already specifies native markup, supported panel inputs, theme variables, both layouts, logical styles, no private APIs or DOM manipulation, preservation of Store data, native lifecycle helpers and bounded subscriptions. Extend these policies rather than replace them. PLAN still prioritizes owner acceptance; reconcile with the recovered owner-approved HAUI-first ordering before another functional increment.

### Proposed documentation-only change set

| Path | Proposed change |
| --- | --- |
| docs/README.md | Create human-readable index, canonical authority map and progressive reading path. Include all existing documents after inventory. |
| docs/FRONTEND.md | Single canonical frontend architecture entry: public contracts, inherited documented CSS hooks, semantic native controls, centralized fallbacks, custom themes, both selectable views, accessibility, localization, size budget and upgrade resilience. Extract existing frontend guidance without losing implemented behavior or rationale. |
| docs/HA_UI_COMPLIANCE.md | Consolidate cumulative audit into current requirements, findings, source register, exact version evidence, exceptions and open verification gates. Retain historical audit provenance and provisional ID mapping. Do not mark untested behavior verified. |
| docs/ARCHITECTURE.md | Keep general architecture and link frontend policy; avoid duplicated normative guidance. Preserve security, persistence and backend contracts. |
| AGENTS.md | Require frontend policy and audit consultation for visual changes; exact upstream contract verification and release review. Preserve authorization and progressive reading rules. |
| docs/TRACEABILITY.md | Register HAUI-REQ-001–010 after checking collisions, link audit findings, tests and acceptance status. |
| docs/QUALITY.md | Link frontend acceptance matrix; retain stronger WCAG requirements and 65000-byte cap. |
| docs/COMPATIBILITY.md | Link frontend source register and release triage to existing COMP-001; distinguish Core tests, synthetic frontend and real HA evidence. No new scheduler or floor change. |
| docs/STATUS.md, docs/ROADMAP.md, .agent/PLAN.md, .agent/HANDOVER.md | Reconcile published SHA, pending acceptance, owner-approved HAUI-first sequence, next safe action and authorization boundaries. Preserve historical evidence. |
| docs/adr/ | Assess need for a durable decision record and available ID; do not invent approval references or publish private conversation. |

Prefer retaining existing paths initially; this is a proposed conservative organization, not an approved relocation decision. Before preparing an exact candidate, inventory the complete tree and inbound links (README, AGENTS, docs, .agent, scripts, workflows and known external references). Validate relative links, anchors, canonical authority and cold-start usability. No link checker executed yet. Keep repository documentation in English. Separate documentation publication authorization from subsequent Codex code work. No repository writes, tests, installs or Codex execution. Static audit gaps from revision 16 remain open; the proposed change set is not a completed DOC-001 increment.


## Corrective candidate — 2026-12-07

Source review dated 2026-12-07. The base is a0db48c. The code location for
WP1–WP8 is `frontend/src/panel.ts`. Test additions are in the grouping
fixture and its exact assertion manifest. The current distributable was regenerated from the corrective source.
See the [final focused validation](#final-focused-validation--2026-12-07)
for candidate-specific browser evidence and remaining real-HA gates.

| Package / requirements / audit | Decision and exact source evidence | Disposition and remaining evidence |
| --- | --- | --- |
| WP1–WP2 / REQ-002–005 / AUD-003–005, 011 | Outer surface inherits the HA wrapper background. [Main wrapper, 20261125.4](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/home-assistant-main.ts), [theming](https://contributors.home-assistant.io/frontend/architecture/theming/), [data table, 20261125.4](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts). Use optional toolbar and table overrides with a card-surface fallback. Share surface, divider and spacing; adopt spacing, heading, content width and focus hooks with legacy or browser fallbacks. [Core tokens](https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/core.globals.ts), [Typography](https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/typography.globals.ts), [Semantic colors](https://github.com/home-assistant/frontend/blob/20261125.4/src/resources/theme/color/semantic.globals.ts). | The obscuring host rule is removed in source. **Unverified** in HA. The toolbar hook can be set by a theme, but host propagation and its use by all native toolbars remain unverified. Inherit native control color scheme from the host; when HA does not supply one, browser defaults apply. Stock/custom themes, gradients, transparent sticky surfaces and contrast require real-browser evidence. |
| WP3 / REQ-003, 006, 008 / AUD-001, 007–008 | Keep current navigation and narrow fallback; rely on the documented custom-panel inputs and existing wrapper insets. [Custom panels](https://contributors.home-assistant.io/frontend/custom-ui/panel/), [wrapper, 20261125.4](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/custom/ha-panel-custom.ts). | **Blocked** for native sidebar toggling until a stable external contract is established. The internal event is implementation evidence only. Mobile host behavior remains **unverified**. |
| WP4–WP5 / REQ-002–005, 008 / AUD-006, 012–015, 018 | Keep native dialogs and guarded flows; consume optional dialog surface, radius and width hooks, fullscreen geometry and a 48 px close target. Use button and switch hooks with native controls. View popover uses browser anchor placement when supported with a logical-end fallback. [Dialog](https://contributors.home-assistant.io/design/components/dialog/), [dialog source](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dialog.ts), [button](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-button.ts), [switch](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-switch.ts). No new motion or tooltip timing dependency. | **Unverified** runtime. Grouping fixture checks fullscreen width and close target. Confirm anchor collision, legacy browser fallback, dropdown focus, screen readers, tooltip timing and guarded editing. Existing fixed borders are retained as scroll dividers. |
| WP6 / REQ-002, 004–005, 008 / AUD-016–017, 020 | Adopt shared table and card surfaces, retain table semantics, and expose sort direction only on the active column. Keep disclosure, whole-row activation and canonical query. [Data table](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts), [list guidance](https://contributors.home-assistant.io/design/components/list/). | **Unverified** runtime. Fixture covers sort semantics and prior disclosure. Test live updates, pagination, zoom and AT. Dashboard-only additions are **not applicable** to this inventory. |
| WP7–WP8 / REQ-002, 008 / AUD-005, 007, 011–019 | Preserve localized messages and edit recovery. Mark the live inventory status busy until loading settles, and use the focus token with a current-color fallback. [Accessibility guidance](https://contributors.home-assistant.io/design/foundations/accessibility/). | **Unverified** runtime. Fixture adds dynamic theme assertions and retains RTL and focus restoration. Check announcement timing, 320 px reflow, 200% zoom, manual keyboard/touch and contrast in the owner lab. |
| WP9 / REQ-001, 003, 006–007 / AUD-001, 008–009, 021–022 | Retain COMP-001. Source pair 2026.12.0 / 20261125.4 as above. Radius and spacing definitions checked at the historical 20260930.5 and 20261028.4 tags as well. See the versioned token register above and [compatibility policy](COMPATIBILITY.md). | **Unverified** for the exact stable/beta window. Sampled source checks give no installation evidence. No scheduling or supported minimum change. |
| WP10 / REQ-005, 009–010 / AUD-010, 022 | Share surface, divider, padding and switch thumb styling. Retain the package gate and exact fixture counts. | Raw size gate passed in the final focused validation. Official Python CLI execution and real-HA acceptance remain pending. |

Component-source hooks are optional inputs to the local CSS. Their use
does not make the host components public runtime APIs.


### Focused size gate — 2026-12-07

Local HEAD and remote were both a0db48c before validation. The authorized
`python scripts/dev.py build` failed to parse at line 284 under Python
3.12.14: `SyntaxError: multiple exception types must be parenthesized`.
Python 3.14 was unavailable. The same underlying npm type-check and Vite
production build steps passed using the existing pinned dependencies.
Build output notices matched the shipped notices. Raw output is 65,420 B,
up 448 B (0.69%) from the 64,972 B shipped baseline and 420 B over the
65,000 B cap. The oversized build was left in ignored frontend/dist.
The shipped asset was not replaced. Package, translations, all fixtures,
real HA and frontend-ci were not run.

Review the new CSS for redundant fallbacks, shared geometry and duplication
in the visible toolbar/dialog/table styles. Preserve tokens, focus, RTL
and all workflows. Rebuild and remeasure only after a scoped correction
is authorized. Keep the existing size and package gates.


### Final focused validation — 2026-12-07

One authorized reduction round consolidated CSS colors, hover and overflow
rules, reused button declarations and removed redundant CSS terminators
in the existing template compactor. No dependency or gate changed.

Node 24.22.3 ran the pinned TypeScript 6.0.3 and Vite 8.3.8 steps
successfully. Regenerated the checked-in panel asset. The unchanged notices
matched the build. Raw output is **64,952 B**, 468 B below the oversized
build and 20 B (0.03%) below the 64,972 B shipped base. The 65,000 B
cap leaves 48 B. Gzip is 20,808 B using the repository package method.

Python 3.14 remains unavailable. The package function from
`scripts/dev.py` ran directly with its standard-library dependencies
on Python 3.12.14. Asset parity, archive integrity and required members
passed. The existing translation unit check passed. The existing
synthetic browser runner used installed Playwright 1.62.1 and system
Chromium 156.0.8078.79 instead of the lockfile Playwright and bundled
Chromium. It exercised the same assertions and JUnit output:
grouping 81, lab-corrections 30, localization 7, preference-switches 51.
All four fixtures passed without recorded errors. The alternate path
does not exercise the Python CLI wrapper, its integrated report stages,
or the pinned browser/runtime pair. Neither the official frontend-ci
command nor CI, full, backend validation or real HA ran in this round.

Keep real theme inheritance, visual/functional HA acceptance, manual
accessibility, exact pinned frontend validation and independent review
open. Commit and push require owner authorization.


### Publication checkpoint after independent review

The non-interactive preview shares the same theme surface, border and
padding rule as the inventory card. The lab-corrections fixture verifies
the preview surface, layout and non-interactive state without changing the
169 counted assertions. Repeated strict typing, production build,
package verification, translations and all four fixtures passed using
the same alternate environment. The final asset is 64,958 B raw
(42 B of headroom) and 20,810 B gzip. Verify publication from the live
branch tip. Official Python 3.14 frontend validation, candidate CI,
full WSL2 and real Home Assistant acceptance remain pending.


## Structural correction

Core 2026.12.0 / frontend 20261125.4. The following tagged source is
visual and interaction evidence. The custom panel continues to use its
documented registration and inputs, native dialog, popover and details,
and CSS fallbacks. It imports no host frontend components.

- WP1 / Media header: [ha-panel-media-browser.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/media-browser/ha-panel-media-browser.ts), [ha-top-app-bar-fixed.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-top-app-bar-fixed.ts).
- WP2 / Devices toolbar and dropdowns: [ha-config-devices-dashboard.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/config/devices/ha-config-devices-dashboard.ts), [hass-tabs-subpage-data-table.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/hass-tabs-subpage-data-table.ts), [ha-dropdown.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown.ts), [ha-dropdown-item.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown-item.ts).
- WP3 / Filter pane and sheet: [ha-filter-pane.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane.ts), [ha-filter-pane-chip.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane-chip.ts), [ha-filter-floor-areas.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-floor-areas.ts), [ha-filter-integrations.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-integrations.ts), [ha-bottom-sheet.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-bottom-sheet.ts).
- WP4 / Grouped list: [ha-data-table.ts](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts).

The grouped-list root cause was a descendant selector that applied
the heading width to nested count spans. The local heading wrapper
now owns its width and the badge keeps its independent dimensions.
The inventory uses one filter state, retains the existing permission
projection and uses generation checks for superseded subscriptions.
The filter sheet breakpoint is evaluated when opening. Resizing across
the breakpoint with the panel already open still requires owner review.
Category-specific iconography and full keyboard/assistive-technology
comparisons with Devices remain unverified.

Owner baseline evidence and failed visual acceptance are recorded in
[STATUS](STATUS.md#owner-validation-of-df17cee-and-structural-follow-up).
The structural candidate requires a new comparison with Media and
Devices in the isolated lab.


### Structural candidate validation

Strict TypeScript and the pinned Vite build passed. The tracked bundle
matches the build and measures 64,977 B raw and 20,925 B gzip, with 23 B
below the 65,000 B cap. License parity, the repository package function
and the panel translation unit check passed. The same synthetic runner
on installed Playwright 1.62.1 and Chromium 156 passed at both 1280 px
and 320 px: grouping 97, lab-corrections 30, localization 7 and
preference-switches 51 at each width. Python 3.14 and the pinned browser
were unavailable. Official frontend-ci, full, CI and real HA were not
run for this candidate.

In the owner lab, compare the header and view menu against Media, and
the toolbar, grouping, sorting, pane and bottom sheet against Devices.
Use stock light and dark plus a custom theme. Verify English, Spanish
and RTL, keyboard focus, escape/outside dismissal, 320 px reflow, resize
with the pane open, long grouped labels, tab order and announcements.
Check filter counts, range validation and paging with restricted users,
and repeat the existing editing and persistence scenarios.


### Structural review corrections H-01–H-03

The published structural baseline is 99552c6. H-01 separates the
trigger's expanded state from its localized active-filter badge.
Opening or closing it changes disclosure state without changing the
filters. Native dialog close restores focus to the trigger. H-02 keeps
existing rows visible during an immediate filter request but replaces
the result total with live loading feedback. The mobile action cannot
confirm a count while the request is pending. A superseded response
cannot settle the current request, and a current rejection replaces
loading with the existing error message. A later filter edit can recover.
Authorization, request schema and subscription generation are unchanged.

Strict types, Vite, package verification and the panel translation unit
check passed using the installed alternate environment. Four synthetic
fixtures passed at each of 1280 and 320 px (108 grouping, 30 lab fixes,
7 localization and 51 preference-switch assertions). The grouping
fixture covers delayed, superseded, rejected and recovered subscriptions,
native close, focus return and independent active-count semantics.
The bundle is 64,964 B raw and 21,000 B gzip, 36 B under the raw cap.
Source diff whitespace passed. The full diff check flagged existing
whitespace in a Lit literal on the regenerated minified line. The asset
matches the verified build byte for byte. Official Python 3.14 frontend
validation and full WSL2 later passed on the published checkpoint. See
[owner validation](VALIDATION.md#owner-validation-of-0ea2ab2) for the
separate visual rejection and open gates.

H-03 remains pending. In the owner lab, open Filters on desktop, narrow
the viewport below 760 px with the pane still open, then repeat in
reverse from the mobile modal. Record pane geometry, modality, focus,
and retained selections both before and after closing and reopening.
Compare the same candidate against Media and Devices in real HA.


### HAUI-01 header and view overflow

The published implementation follows the single-row geometry of
[Media](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/media-browser/ha-panel-media-browser.ts#L94)
and [Map](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/map/ha-panel-map.ts#L22).
The 56 px border-box fallback, title normal weight and ellipsis,
app-header colors and border, and logical spacing are derived from the
[fixed app bar](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-top-app-bar-fixed.ts#L25).
The panel uses its own semantic header and no additional safe-area padding;
check the [host wrapper](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/custom/ha-panel-custom.ts#L168)
in the exact owner environment.

#### Cross-panel source evidence

The comparison uses [Core 2026.12.0's frontend pin](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/frontend/manifest.json)
and frontend [20261125.4](https://github.com/home-assistant/frontend/tree/088640642c8c27ea762641867c4ce07c1d01d5bd).
The following behaviors are **OBSERVED** in that tagged source.

| Panel | Layout, navigation and actions |
| --- | --- |
| [Media](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/media-browser/ha-panel-media-browser.ts#L94) | Single-pane fixed app bar with localized title, sidebar navigation at root and back navigation for deeper media. Direct media actions and a labelled three-dot view picker, decorated options and primary-color treatment for the current choice. The `wa-select` event supplies the selected item's value. |
| [Map](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/map/ha-panel-map.ts#L22) | Same single-pane shell and narrow behavior. Localized title and a direct, administrator-only Edit zones icon outside demo mode. No overflow menu in this header. |
| [Calendar](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/calendar/ha-panel-calendar.ts#L123) | [Two-pane app bar](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-two-pane-top-app-bar-fixed.ts#L13) aligns the title with the selector pane above 750 px of measured content width. With the pane closed, the title becomes a checkbox picker. Refresh stays direct; administrator-only Create calendar moves between pane footer and picker. |
| [To-do](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/todo/ha-panel-todo.ts#L181) | Same two-pane layout and measured content-width threshold. The compact title picker indicates the selected list. A separate [overflow](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/todo/ha-panel-todo.ts#L272) holds list commands; its empty trigger label is not the accessibility model for Batteries. |
| [Home](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/home/ha-panel-home.ts#L324) | Delegates to [hui-root](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/lovelace/hui-root.ts#L590), which owns the fixed dashboard header, title/tab/subview variants and contextual sidebar/back navigation. It applies [dashboard-specific widths and insets](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/lovelace/hui-root.ts#L1484), with [conditional overflow](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/lovelace/hui-root.ts#L390) when actions are not promoted to direct buttons. |

The [shared fixed app bar](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-top-app-bar-fixed.ts#L110)
and dashboard use the 56 px default `--header-height`, normal-weight
`--ha-font-size-xl` titles, reduced start spacing when narrow, app-header
colors and safe-area handling. The two-pane variant adds independently
scrollable regions and a shared title/pane width. Media's
[icon button](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-icon-button.ts#L73)
defaults to a 48 px hit target. Its
[dropdown](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown.ts)
uses a slotted trigger, Web Awesome collision handling and selected-trigger
styling. Its [items](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown-item.ts)
support decorative icons and selection styling. See the [earlier audit](#official-source-register)
for applicable theme and dropdown guidance.

Media and Map support the single-row choice with a direct Settings action.
The split selectors and dashboard routing solve different needs. Devices
remains the later toolbar reference. The
[external custom-panel contract](https://contributors.home-assistant.io/frontend/custom-ui/panel/#what-a-panel-gets)
is **DOCUMENTED**. Internal component reuse and an external
sidebar-toggle mechanism are **UNVERIFIED**. The
[tagged resolver](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/partial-panel-resolver.ts#L37)
shows separate lazy loads for Media and the custom-panel wrapper.
Component registration on fresh direct entry, dependency availability
after navigation, stable/beta compatibility and real-HA behavior remain
**UNVERIFIED**. Internal reuse remains unapproved.

The native popover retains its anchor and viewport fallback, uses
decorative Cards and Table icons and indicates the current choice with
an accessible pressed state. Opening focuses the active choice. A
labelled trigger, native buttons, the narrow Home link, direct Settings
access and view persistence remain. Private implementation helpers now
use native class-private methods for size compaction under the existing
ES2022 target. No internal Home Assistant components or new dependency
were introduced.

Owner acceptance checklist: compare the baseline and candidate against
Media and Map on the same supported HA revision and browser. Check
header/sidebar divider alignment, zoom and 320 px reflow, touch targets
and insets on mobile, RTL, light/dark/custom theme contrast, long EN/ES
titles, menu anchoring and clipping, keyboard activation, Escape, outside
dismissal and focus return. Switch Cards/Table, reload to verify
persistence and open Settings and the narrow Home link. Confirm
toolbar and filter behavior remain as before; H-03 stays open.

Alternate local validation passed strict TypeScript, Vite, bundle and
license parity, the repository package function and translations. All
four synthetic fixtures passed at both 1280 and 320 px (203 assertions
per width). A separate trusted Chromium keyboard/pointer check passed
Enter/Space, Tab, Escape, outside dismissal, focus return and persisted
view selection in light LTR and dark RTL. The fixture checks custom
header colors and sizing. Raw 64,963 B, gzip 21,160 B, 37 B headroom.
Official Python 3.14 frontend validation with the pinned browser, CI
and real HA acceptance were not run for this candidate.

#### Publication and owner visual review

HAUI-01 was published at `c281ba04874355ffac3746f8ee8671dda6f1ddf4`.
The owner reported improved header alignment, typography, compact view
menu and icons. Dropdown corners and item styling still diverge from
native Home Assistant. This partial visual acceptance leaves the
remaining real-HA checklist, H-03, official frontend, matching CI and full
WSL2 validation of this runtime open. Shared native-aligned dropdown
styling is the next priority, followed by the Devices-style toolbar.
Filters and later visual blocks remain pending.

#### Pending HAUI-01 requirement — native mobile sidebar navigation

The owner observed that native Home and Media show the sidebar hamburger
and notification indicator on mobile. Batteries shows an underlined Home
link that displaces the title. Native sidebar navigation remains pending
for HAUI-01. A public external-panel contract for invoking the native
sidebar and presenting the indicator remains unverified. Keep this
owner observation separate from contract evidence. At the real-HA gate,
compare the three headers on the same narrow viewport and check sidebar
access, indicator placement and title alignment.

### Shared dropdown styling candidate

View, grouping and sorting now share one themed popover and row treatment.
The Media and Devices references above motivate a content-sized surface,
compact rows and explicit selection treatment. The panel uses optional
inherited radius, spacing, typography, focus and shadow hooks with local
fallbacks. The menu no longer inherits dialog styling. Rows retain native
button semantics, with no border and a transparent resting background.
The existing popover anchors, fallback placement, icons and pressed
states remain. Native private names on panel rendering helpers let the
production minifier recover space without changing the controls.

Focused alternate validation passed strict TypeScript, Vite, distributed
bundle and license parity, and the repository package verification
function. The four synthetic fixtures passed at both 1280 and 320 px
(221 assertions per width). The grouping fixture added 18 checks for
LTR/RTL bounds, theme overrides, row geometry and selected styling across
all three menus. It caught an RTL wrapping issue on desktop before the
final content-sizing rule was applied. The bundle is 64,884 B raw and
21,161 B gzip, with 116 B of raw headroom.

The standard frontend command requires Python 3.14. Alternate validation
used the package function with Python 3.12 and the synthetic runner with
existing Playwright 1.57.0 and system Chromium 156.0.8078.79.
Official tooling, matching CI and full WSL2 validation remain pending.
Verify actual Media/Devices visual parity, dark and custom themes,
long localized labels, edge collision and legacy anchor fallback in
the owner lab. H-03, the Devices-style toolbar and later blocks stay open.

### HAUI-02 inventory toolbar and dropdown refinement

The owner reported more compact dropdowns and improved appearance at
`dc094043428373967107cb8f16b106c34966acb0`. Visual acceptance remained
partial. The mobile sidebar finding remains under HAUI-01.

The [Devices dashboard](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/config/devices/ha-config-devices-dashboard.ts),
[table](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/data-table/ha-data-table.ts),
[search](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/input/ha-input-search.ts),
[filter trigger](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane-chip.ts)
and the [Media and dropdown references](#cross-panel-source-evidence)
remain the visual evidence. The component catalog does not establish a
public external-panel contract and direct-entry availability for these
controls. Keep native search, buttons and popovers with inherited Home
Assistant typography, semantic radius, spacing, surface and color hooks.
The toolbar uses the existing toolbar background hook and wraps on narrow
screens. Header typography and the filter pane are outside this change.

Parameterized EN/ES labels identify grouping, sort field and sort
direction. Search includes the current confirmed count or query feedback
in its placeholder and retains a stable accessible name and separate
live status. Sorting lists each field once. The shared dropdown uses a
medium surface radius, compact rows, accent-colored selection, keyboard
focus outlines and native disabled options. Group actions have a divider
and decorative icons. Escape and option activation restore focus through
the shared dropdown logic. Native private names on non-reactive
implementation details let the build minifier compact their references.

Focused alternate checks passed strict TypeScript 6.0.3, Vite 8.3.8,
distributed bundle and license parity, the repository package function
under Python 3.12.14, and EN/ES key and substitution parity (135 keys).
Synthetic Chromium 156.0.8078.79 with existing Playwright 1.57.0 passed
grouping (143), lab corrections (30), localization (7) and preference
switches (51) assertions at both 1280 and 320 CSS px. A separate trusted
keyboard check within those runs verified Enter/Space activation, Tab
focus and Escape dismissal with focus return for Grouping and Sorting.
It exposed an Escape focus gap before the shared correction. Final
bundle: 64,607 B raw, 21,246 B gzip, 393 B raw headroom.

In the owner lab, compare toolbar geometry, native typography, result
placeholder, dropdown corners and selected/hover/focus/disabled states
against Devices and Media. Check light/dark/custom themes, long EN/ES
labels, 320 CSS px and RTL, authorized and delayed counts, sort direction
in both views, and keyboard and pointer dismissal at viewport edges.
Official Python 3.14 frontend validation with the pinned browser,
matching CI, full WSL2 and real-HA acceptance remain pending. H-03,
native sidebar navigation and later visual blocks remain open.

### HAUI-02b native toolbar and dropdown fidelity

The owner partially accepted published HAUI-02 at
`410f120a9b856d35f9baad977822b0fd53a05670`. Desktop feedback covered
control typography, selected option colors, labels and search. At
393 × 852 CSS px the Devices control row scrolled horizontally while
Batteries wrapped across several rows.

Targeted frontend 20261125.4 comparison:

- [Devices dashboard](https://github.com/home-assistant/frontend/blob/20261125.4/src/panels/config/devices/ha-config-devices-dashboard.ts#L830)
  passes the localized inventory count to Search. The
  [English message](https://github.com/home-assistant/frontend/blob/20261125.4/src/translations/en.json)
  uses “Search” plus count and the pluralized inventory noun. The panel
  uses its own battery noun and confirmed authorized count.
- [Subpage data table](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/hass-tabs-subpage-data-table.ts#L996)
  uses a 56 px scrollable toolbar, space-4 gaps, toolbar background and
  divider tokens, and a 32 px desktop search override. Its
  [selected class](https://github.com/home-assistant/frontend/blob/20261125.4/src/layouts/hass-tabs-subpage-data-table.ts#L1158)
  applies a 1 px primary border, medium weight and quiet primary fill
  independently of keyboard focus. Group and sort use `mdiMenuDown`.
  The selected sort item carries the direction arrow. Group actions use
  `mdiUnfoldLessHorizontal` and `mdiUnfoldMoreHorizontal`.
- [Filter chip](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-filter-pane-chip.ts#L47)
  wraps an assist chip and supplies a 10 px shape. The
  [chip base](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/chips/ha-chip-base.ts#L334)
  uses a 32 px control, HA body family, normal weight and a 0.875rem
  label with 1.25rem line height. [HA button](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-button.ts#L60)
  has separate medium-weight action geometry. [Search](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/input/ha-input-search.ts#L36)
  uses `mdiMagnify`, default 40 px height and configurable radius. Its
  [input base](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/input/ha-input.ts#L553)
  uses neutral-60 for placeholder text.
- [Dropdown](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown.ts#L96)
  uses the dropdown font-size hook and card surface with space-1 padding.
  The [item](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-dropdown-item.ts#L64)
  uses space-10 minimum height, medium selected weight and separate
  selected hover fill. Effective inherited Web Awesome letter spacing,
  corner and shadow defaults remain unverified in the owner environment.

Use native controls and public theme hooks. Public external-panel
contracts and guaranteed direct-entry availability for the internal HA
controls remain unverified. Keep independent focus and selected styles,
one action scroll row and a separate Search field ahead of the mobile
row in keyboard order. The confirmed count remains in the accessible
live region. Pending, error and empty states remain visible. Exact
unfold icon paths use the existing Material Design Icons 7.4.47 license.

**Navigation priority.** HAUI-01b precedes HAUI-03. The Home link leaves
Batteries. Native [ha-menu-button](https://github.com/home-assistant/frontend/blob/20261125.4/src/components/ha-menu-button.ts)
opens the sidebar in place and handles `hass-toggle-menu`, notifications,
localization, preferences, kiosk mode and subscriptions. Its public
external-panel contract, context availability and direct-entry
registration remain unverified. No navigation implementation is in this
candidate. HAUI-04 tracks mobile table word fragmentation, native
responsive list presentation, table typography, sort-arrow placement
and group-header styling.

Focused alternate validation passed strict TypeScript 6.0.3, Vite 8.3.8,
repository package verification under Python 3.12.14, build/distribution
and license parity, and 135 EN/ES keys with matching substitutions.
All four fixtures passed at 1280, 320 and 393 CSS px (145 grouping,
30 lab corrections, 7 localization and 51 preference-switch assertions
per width). The alternate driver used existing Playwright 1.57.0 and
system Chromium 156.0.8078.79. Trusted checks covered use of Tab to
bring Sorting into view in both directions on mobile, in-bounds
positioning after scrolling, Enter/Space, Escape and focus return.
Desktop also verified distinct selection, hover, keyboard focus and
outside dismissal. Production bundle: 64,955 B raw, 21,647 B gzip,
45 B under the raw limit. The earlier oversized local builds were
superseded by typed reuse of translation and preference references.

The owner lab should compare actual fonts, letter spacing, colors,
corner and shadow rendering, touch scroll, long translated labels,
indicator direction and label readability, count and error announcements,
and anchor fallback on the supported browsers. Official Python 3.14
frontend validation with the pinned browser, matching CI, full WSL2
validation, H-03 and real-HA acceptance remain pending.

### HAUI-02c toolbar and dropdown viewport containment

Owner lab observations on published `a158f17`: desktop Filters appeared
after Search. Devices places Filters at the leading edge and divides
its integrated filter column from the remaining controls through the
toolbar and content. Batteries typography appeared larger, Search was
taller, and spacing, padding and surface differed. Cards touched the
toolbar divider. The owner observed improved selection styling and
smaller, darker group-action icons. On mobile, the separate Search row
and single touch-scroll row worked at 393 CSS px. At 375 × 667 CSS px,
Sorting opened past the right edge from a partially visible trigger.
Grouping text could be accidentally selected. Four batteries were
insufficient to validate vertical list scrolling.

Sources at frontend 20261125.4, commit
`088640642c8c27ea762641867c4ce07c1d01d5bd`, paired with Core 2026.12.0:

- [Devices subpage table](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/hass-tabs-subpage-data-table.ts#L572)
  gives the open filter pane a leading toolbar section. Its
  [toolbar rules](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/hass-tabs-subpage-data-table.ts#L996)
  use 56 px total height, space-4 padding and gaps, the toolbar
  background hook with primary-background fallback, a divider, and
  32 px desktop Search at the native desktop breakpoint.
- [Chip base](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/chips/ha-chip-base.ts#L385)
  defines normal-weight body text, a 0.875rem label default, 1.25rem
  line height and 18 px icons. [Filter chip](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-filter-pane-chip.ts#L47)
  sets a 10 px shape. [HA button](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-button.ts#L58)
  uses medium action weight. [Search](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/input/ha-input-search.ts#L35)
  defines configurable height and radius. [Typography tokens](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/resources/theme/typography.globals.ts#L6)
  specify Roboto, Noto, sans-serif and a scale-adjusted 14 px medium
  size. Rendered fonts and exact effective letter spacing in real HA
  remain unverified.
- [Dropdown](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-dropdown.ts#L95)
  uses Web Awesome's popup with available-size and safe-area adjustments.
  [Items](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-dropdown-item.ts#L75)
  color slotted icons with `--ha-color-on-neutral-normal`. Keep the
  existing Material Design unfold paths and use 24 px action slots.
  Public external-panel contracts and direct-entry availability for the
  internal controls remain unverified.

Desktop DOM and visual order now lead with Filters, providing the
leading control for the future pane without changing the existing filter
dialog. The layout uses a matched 32 px Search and actions. On mobile,
Search is sticky on its own row and the three actions scroll below it.
Selection is suppressed only on action buttons. Cards use a theme
spacing token independently of the confirmed-count announcer.

A partially visible trigger still has its full layout rectangle, so an
anchor placement can follow its clipped portion outside the viewport.
A synthetic 375 px case reproduced negative inline placement even with
anchor centering. Mobile toolbar popovers now center within the safe
inline viewport while anchoring vertically to the trigger. Desktop
keeps anchor centering. The shared top-layer menu can flip vertically
and constrains height with internal scrolling. The fixed fallback uses
viewport and safe-area insets. The build minifier uses an explicit
allowlist of Lit state-only property names. HA inputs, persisted keys
and WebSocket payloads retain their original names.

HAUI-01b remains urgent before HAUI-03. HAUI-04 records the owner's
full-width list and normal device-name weight requests alongside
table typography, row heights, group backgrounds, chevrons, spacing,
sort-arrow placement, mobile responsive presentation and words broken
in narrow cells (Área, Temperatura, Normal). Future lab data should
include enough batteries, areas, states and long names to test
vertical scrolling, grouping, filtering and pagination.

Focused alternate validation passed strict TypeScript 6.0.3, Vite 8.3.8,
repository package verification under Python 3.12.14, bundle and license
parity and 135 EN/ES keys with matching substitutions. Four fixtures
passed at 1280 × 900, 320 × 667, 375 × 667 and 393 × 852 CSS px, with
156 grouping, 30 lab corrections, 7 localization and 51 preference
assertions per viewport. The checks use both inline edges and directions,
partially visible triggers and a simulated non-anchor stylesheet.
Trusted Chromium 156 with existing Playwright 1.57 verified touch
scrolling, the stationary Search field, keyboard reveal, menu geometry,
Escape and focus return. Later testing after a touch fling reproduced
horizontal movement with anchor centering. The final mobile rule uses
an explicit block anchor and independent fixed inline insets.
The bundle is 64,830 B raw and 21,762 B gzip, with 170 B raw headroom.

Owner acceptance checklist:

- Compare Filters at the leading edge, control heights, rendered fonts,
  spacing, surface and divider with Devices on desktop. Check card
  spacing in grouped and ungrouped Cards.
- At 320, 375 and 393 CSS px, swipe across the action row and open Grouping
  and Sorting from both partially visible edges in LTR and RTL. Check
  that Search remains stationary, the page does not scroll horizontally,
  and long menu content remains reachable. Repeat with a short viewport,
  safe-area insets and a browser using fixed fallback positioning.
- Check keyboard focus, Escape and outside dismissal, custom themes,
  group icon contrast, localized labels and authorized count feedback.
  Retain larger-data vertical scrolling and pagination verification for
  the planned laboratory data task.

Official Python 3.14 frontend validation with the pinned browser,
matching CI, full WSL2 validation, H-03 and real-HA acceptance remain
pending.

#### Blocking build correctness follow-up

The template transform introduced in `ca67d9e` collapsed whitespace
around CSS colons. In the distributed bundle, `.range :is(input,select)`
and `.dense :is(th,td)` became compound selectors, so the intended
descendant width and table padding rules did not apply. The transform
also treated whitespace in HTML and CSS literals as formatting without
checking its semantics.

Controlled Vite 8.3.8 builds of the same HAUI-02c source and settings
measured 64,830 B raw / 21,762 B gzip with the transform and 69,729 B
raw / 22,445 B gzip without it. The transform saved 4,899 B raw and
683 B gzip. Simple removal exceeded the JavaScript cap by 4,729 B.
Gzip measurements use the repository's Python gzip procedure.

The final build passes HTML literals intact to Lit and uses
[Vite asset URL handling](https://vite.dev/guide/assets.html#importing-asset-as-url)
for a separate packaged static stylesheet. The public Home Assistant
HTTP registration serves it alongside the module at the same origin.
The panel loads the stylesheet once before element registration and
passes only this trusted package resource to
[Lit styling](https://lit.dev/docs/components/styles/#using-expressions-in-static-styles).
Package verification checks both artifacts byte for byte and includes
them in the archive. This adds one local startup request. A missing
stylesheet fails module initialization, so deployment must ship and
serve both matching files together.

The interim Rolldown property allowlist targeted plain
[`state: true` Lit fields](https://lit.dev/docs/components/properties/#internal-reactive-state)
declared in the static properties map. They have no decorators,
attribute mapping or reflection. Lifecycle string lookup names only
the public `hass` property, and the allowlist did not include HA inputs,
storage keys or protocol fields. The final build removes the allowlist
because supported asset handling leaves enough budget and eliminates
coupling between Lit state names and build configuration.

The packaged bundle restores both selectors, with computed-style checks
for range input width and dense table cell/header padding. The fixture
also checks the full confirmed-count announcement, and localization
checks spacing in the Spanish parameterized text and accessible name.
Strict TypeScript, Vite, asset/license parity, package verification
using a temporary Git index for the new asset, and the translation
catalog unittest passed. All four synthetic fixtures passed together
at 375 × 667 CSS px (247 assertions). At 1280, 320 and 393 CSS px the
same production assets passed grouping, lab corrections, preferences
and trusted toolbar input. The first matrix run failed localization
because its fetch stub counted the new stylesheet request as a language
request. The 375 px rerun passed after limiting the stub's scope to
dictionaries. Official Python 3.14, the pinned browser, CI, full WSL2,
H-03 and real-HA acceptance remain pending, including verification that
the official lab serves and loads the stylesheet on direct entry.

Final production JavaScript: 55,587 B raw / 18,672 B gzip, 9,413 B raw
headroom. The stylesheet is 12,720 B raw / 3,674 B gzip.

#### Versioned two-asset contract

The owner approved separate non-executable CSS under the existing raw
JavaScript limit. The earlier unversioned stylesheet and module failure
behavior are superseded. The supported Vite relative asset URL now
points to a content-hashed file in the dedicated Home Assistant static
styles directory. The package check requires one identical built and
distributed stylesheet, verifies the module reference and includes it
in the archive. Stable CSS URLs were rejected because they could return
new CSS to old code. Hashing the JS entry as well would require a
manifest or another server-visible version selector and would still not
make file-by-file deployment atomic. Keep the stable module entry and
require a full page refresh after deploying the pair.

A stale module can only request its own stylesheet path. If that path
is gone or the fetch fails, the panel registers a diagnostic-only view,
including a reload button. Network failures, non-OK responses, invalid
CSS MIME responses, empty bodies and a ten-second timeout follow that
path. No inventory subscription is opened and no inventory renders
without its styles. See [the permanent asset contract](FRONTEND.md#packaged-panel-assets)
and [Vite asset handling](https://vite.dev/guide/assets.html).

Alternate validation passed strict TypeScript, Vite, bundle and license
parity, CSS/package integrity and the translation unittest. Package
verification rejected an injected obsolete stylesheet. All four
synthetic fixtures passed at 1280, 320, 375 and 393 CSS px with 249
assertions per viewport, including the missing-hash diagnostic and
no-inventory behavior. Trusted toolbar checks passed at the same widths.
Computed descendant-selector regressions remain covered. Production
JavaScript is 56,434 B raw and 19,020 B gzip, with 8,566 B headroom.
The stylesheet is 12,720 B raw and 3,674 B gzip. Official Python 3.14
frontend validation, pinned-browser validation, matching CI, full
WSL2, H-03 and real-HA acceptance remain pending. The owner lab should
verify direct entry, a stale tab after an upgrade, CSS MIME type and
proxy/CSP behavior, refresh recovery, and dynamic HA themes.

### HAUI-02d owner lab corrections

The owner accepted the leading Filters position and Cards separation at
`64b886e`. Toolbar control heights, dropdown typography, selection and
group action icons were visually close to Devices. Toolbar button text
still appeared larger. At 375 × 667 CSS px the owner rejected the
vertical position of Grouping and Sorting. Both opened far below their
triggers, and Sorting was partially visible.

A Chromium probe of the published bundle reproduced bottom alignment at
375 × 667. With a trigger bottom of 174 px, Grouping started at 408 px
and Sorting at 497 px. Both menus ended at 667 px. The computed block
margins were 0 px, `align-self` was `start`, the bottom inset was 0 px,
`position-area` was `none`, and `position-anchor` was `normal`. Turning
the bottom inset to auto moved the menus to the top of the viewport.
Changing only `position-anchor` to `auto` resolved the top anchor and
placed both menus at 174 px. Thus the intended anchor was unresolved
with this explicit-inset configuration, and the remaining bottom
constraint explained the observed placement.

Mobile toolbar menus now explicitly use the implicit popover anchor,
keep the inline axis within the safe viewport, and try the opposite
block side only when placement below does not fit. Bounded height
fallbacks permit menu scrolling. Without CSS anchors, a shared
`beforetoggle` handler measures the trigger and menu, clamps the inline
position, and chooses the adjacent side with space. The native popover
still handles activation, focus and dismissal.

Pinned Devices uses assist chips for grouping and sorting and wraps the
Filters action in a filter pane chip. Its
[chip label rule](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/chips/ha-chip-base.ts#L407-L414)
uses `--ha-chip-label-size` with a literal `0.875rem` fallback, the
chip weight token with normal-weight fallback, and a `1.25rem` line
height fallback. A toolbar action no longer falls back to the general
`--ha-font-size-m` token. Search retains its own typography.
[Devices controls](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/hass-tabs-subpage-data-table.ts#L343-L443)

Alternate validation passed strict TypeScript, Vite, bundle/license
parity, package verification and the translation unittest. Four
synthetic fixtures passed at 1280, 320, 375 and 393 CSS px, with 276
assertions per viewport. The geometry checks require adjacency with a
one-pixel tolerance, cover fully and partially visible triggers, LTR/RTL,
mocked anchor fallback and forced mobile flipping. Trusted toolbar
checks retained touch scrolling, keyboard reveal and Escape/focus
return. JavaScript is 57,381 B raw / 19,390 B gzip, with 7,619 B raw
headroom. The only packaged stylesheet is the referenced hash,
13,288 B raw / 3,799 B gzip.

In real HA, repeat the 375 × 667 placement comparison in the owner's
browser, check chip typography against rendered Devices controls and
repeat touch and keyboard use after installing both new assets. Keep
the versioned asset upgrade and refresh checks, official Python 3.14
frontend validation, pinned browser, matching CI, full WSL2, H-03 and
owner visual acceptance pending.

### HAUI-02e mobile horizontal dropdown anchoring

At 375 × 667 CSS px the owner confirmed that HAUI-02d at
`c0fb445` restored vertical adjacency and improved chip typography.
Horizontal placement was rejected because Grouping and Sorting both
opened at the viewport center. The mobile rule explicitly used automatic
inline margins and center alignment, regardless of trigger position.

Both mobile menus now start at the trigger's logical inline-start edge.
The existing pre-open geometry measurement supplies the menu width and
requested position. The shared viewport clamp moves that position only
when required by the safe inline bounds. This also applies when a
trigger is partially visible in the horizontal toolbar. CSS Anchor
Positioning still governs vertical placement, flipping and bounded
height where supported. The fallback retains its measured vertical
placement. Desktop CSS anchor placement, typography and native popover
interaction remain unchanged. The native
[Devices trigger and option composition](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/layouts/hass-tabs-subpage-data-table.ts#L379-L443)
and [Home Assistant dropdown viewport rules](https://github.com/home-assistant/frontend/blob/088640642c8c27ea762641867c4ce07c1d01d5bd/src/components/ha-dropdown.ts#L95-L132)
remain the references. No internal component reuse was added.

The regression checks the trigger-to-menu vertical gap and compares the
measured menu left edge with the exact clamped coordinate for Grouping
and Sorting in both directions. It covers fully and partially visible
mobile triggers. The fallback harness now strips the anchor support rule
with whitespace-independent matching so it also catches Vite's minified
CSS. It checks which placement path actually ran. The anchor path on
desktop keeps the existing behavior.

Alternate strict TypeScript, Vite, asset/license parity, package
verification and the translation unittest passed. All four synthetic
fixtures passed at 1280, 320, 375 and 393 CSS px with 276 assertions per
viewport. Trusted toolbar checks passed at each width. Distributed
JavaScript is 57,535 B raw / 19,422 B gzip, with 7,465 B headroom.
The referenced CSS is 13,278 B raw / 3,802 B gzip.

Owner lab visual acceptance at 375 × 667 CSS px on published
`0e24d55ee4212e7875e8d6f052144fca7ba040ab`: Grouping aligned with its
trigger, partially visible Sorting opened within the viewport, and
Sorting worked after horizontal toolbar scrolling. Broader real-HA
coverage for both inline edges, RTL and vertical flip remains open,
along with versioned asset upgrade and refresh checks, official Python
3.14 frontend validation, the pinned browser, matching CI, full WSL2,
H-03 and full functional and compatibility acceptance.

Next priority is HAUI-01b native mobile sidebar navigation, followed by
HAUI-03 and HAUI-04.

# Quality requirements

Align with every applicable Bronze, Silver, Gold and Platinum Integration Quality Scale rule. This is self-assessed alignment, not official certification. Generate quality_scale.yaml from the current official rule list during initial implementation; record evidence and reason for each N/A. Do not claim a fixed rule count without verification. Key rules: runtime-data, config-flow-test-coverage, config-entry-unloading, entity-event-setup, appropriate-polling, dynamic-devices, stale-devices, diagnostics, repair-issues, action-exceptions, entity-unavailable, translations, strict-typing, async-dependency and inject-websession where applicable. Use native entity naming, IDs, classes, categories and disabled-by-default conventions. No deprecated APIs in own code. Verify rules against current upstream.

WCAG 2.2 AA across all UI: keyboard, visible unobscured focus, screen reader names/status, color plus text/icon, contrast 4.5:1 normal text and 3:1 large text/relevant controls, 200% zoom, 320 CSS px reflow, dialog focus trap/restore/Escape, alternatives to drag, reduced motion, RTL. Aim for 44px touch targets. Native themes/light/dark, no external fonts, no unsupported metric placeholders. Automated axe/Playwright plus manual keyboard, zoom, NVDA/VoiceOver/TalkBack where available. Automation alone does not establish compliance.

All HA-supported languages, derive list from verified stable upstream metadata, no fixed count. English canonical and fallback. Translate UI, config/options, actions, errors, entities, notifications, accessibility labels, charts; not identifiers/brands/logs. BCP47, UTF-8, locale plural/date/number/unit formatting, RTL. User profile language; per-channel notification language. Custom integration translation JSON directly, verify current requirements. Validate keys/placeholders/locales, pseudolocalization and native review; key coverage is not linguistic quality.

Performance: near-zero idle CPU, no polling by default, bounded memory/storage/tasks, batched writes, no redundant history. Benchmark 25/100/500/1000/5000 devices and unrelated entities, idle/update CPU, RAM delta, startup, loop latency, writes, subscriptions, reload leaks, mobile/desktop. Proposed targets <=10 MB backend delta at 100 devices, 100 reloads and 168h soak before stable; measure and review rather than claim. Debug async/thread safety and blocking I/O. Security scans, no critical applicable known vulnerabilities, least privilege and pinned CI actions before stable.

The first functional validation covers English and Spanish. Both catalogs must cover user-visible messages, including dialogs, validation errors and accessible names. Use formatters for the selected HA user's language, logical CSS properties for layout direction, and a fallback path for unsupported locales. Validate keys and placeholders in CI from actual catalogs, derive full stable coverage from tagged frontend metadata and record human language review separately. The sidebar localization limitation in the stable custom panel API is recorded in the architecture.

See [Home Assistant compatibility and maintenance](COMPATIBILITY.md) for the rolling support window, Core checks and controlled production hotfix process.

The official Silver [coverage rule](https://developers.home-assistant.io/docs/core/integration-quality-scale/rules/test-coverage/) requires over 95% of every module. The project keeps that per-module objective, measures aggregate integration and branch coverage separately and targets complete ConfigFlow coverage. Baseline measurement is pending before an enforcement decision. The integration-local quality_scale.yaml uses the [tagged Core schema](https://github.com/home-assistant/core/blob/2026.12.0/script/hassfest/quality_scale.py). A todo without measured evidence remains unverified. Local reporting, frontend budget and language scope are project requirements, not official tier claims.

## Native UI acceptance

For affected changes verify both views, stock light/dark, representative supported custom themes, dynamic switching, image/gradient backgrounds, narrow viewport, RTL, keyboard/focus, dialog drafts, reduced motion and accessible feedback. Retain WCAG requirements and the 65,000-byte raw packaged JavaScript cap. Record exact version/SHA and distinguish synthetic from real HA evidence. See [Frontend](FRONTEND.md).


### HAUI evidence and acceptance

Apply the [mandatory design procedure](FRONTEND.md#home-assistant-first-design-procedure)
and [component contract catalog](HA_UI_COMPONENTS.md). Record official
frontend, full WSL2, CI and real-HA evidence separately by SHA. Validate
each approved design block in real HA for visual and behavioral parity.
Retain focused checks for disclosure and counts, delayed and failed
queries, keyboard and focus, themes, EN/ES and RTL, and both views.
See [owner validation](VALIDATION.md#owner-validation-of-0ea2ab2).


Technical compliance claims require evidence adequate for the claim under
[Evidence-first verification](RESEARCH.md#evidence-first-verification).
Record security and authorization evidence separately from presentation
and synthetic checks. Maintain manual and real-HA acceptance as required.

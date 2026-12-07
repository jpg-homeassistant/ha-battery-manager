# Testing and evidence

Use pytest and HA-compatible fixtures, parameterized tests, simulated time, observable behavior rather than internals. Ruff, strict Mypy, TS strict, Vitest, Playwright/axe, Hassfest and verified Marketplace validator when applicable. Evaluate upstream pylint plugin and Syrupy only if useful. Proposed coverage >95% per backend module, 100% config flow and notification engine target. Do not lower gates to pass. Foundation tests are not integration tests.

Regression cases: duplicate integrations/Battery Notes; multiple batteries; binary restart; valid zero/invalid values; unavailable after critical; recovery; removed device with pending alert; renamed entity; split/composite devices; listener leaks; excessive writes; Recorder attributes; startup premature alert; quiet-hour recovery; persistent visible/dismissed; partial channel failure; recharge vs replacement; network outage/deep sleep; migration type/count; no Recorder; HA update; uninstall preserves original entities. Also storage failure, timezone, browser close, notify destination changes, permission checks, translations and accessibility.

Initial merge gate: install on real HA, UI Config Flow, actual devices detected, numeric and binary states, unknown/unavailable/zero, cards grouped by room and table, details, live updates, persistence, restart/reload cleanup, light/dark responsive, initial i18n, no own errors/deprecations, applicable CI and initial accessibility/performance checks, owner approval. Record exact commit, integration/HA/Python versions, OS/Container, test steps/results and sanitized evidence. Repeat affected tests after changes. First merge is not stable release.

Stable gate: all approved mandatory scope including notifications, all applicable quality rules with evidence, WCAG AA, full locales, latest stable HA and minimum/exact production Python, aligned constraints, OS and Container real tests, performance/stability, security, documentation, package validation and CI. Beta/nightly compatibility checks are anticipatory. No claim of results until executed. Local execution requires user permission per AGENTS.md.

## Container and OS validation

Recommend isolated Docker testing during development and offer experimental installation before real-system changes. Validate both HA Container and HA OS before stable release; target amd64 and arm64 and record actual coverage, including any untested combination. Container smoke tests must cover installation, config flow, telemetry fixtures, UI, notifications, persistence, restart/reload and migrations as implemented. Record exact commit, image tag/digest, architecture, Python, engine and Compose versions, results and sanitized logs. Do not treat a running container as proof that Device Battery Manager works. The current initial-integration Compose service mounts the integration and test configuration read-only; use Validation for the pinned isolated procedure. Obtain permission for local execution and any destructive cleanup.

## First installation evidence

Exercise native percentage and binary entities with 0, 100, NaN, out-of-range, on/off, unknown, and unavailable states. Include two sources for one set and two configured sets on one device. Verify source rename, move between rooms, loss and restoration, registry removal, unchanged original entities and unchanged unrelated states. Verify persisted edits, restart/reload, one active listener per subscription, stale request rejection and a safe response from global commands while the entry is unavailable.

Use admin and non-admin accounts to check hidden source values and names, denied shared edits, per-user preferences, and the behavior of an active subscription after permissions change. For desktop and mobile, cover card and table parity, keyboard sort and filters, focus restoration, screen reader announcements, contrast, zoom/reflow, both themes, English/Spanish catalogs and an RTL test fixture. Record language checks separately from human linguistic review. Measure startup, idle/update work, memory and subscription growth before expanding the matrix.

Validate branch policy on a draft PR and a ready PR, on the synthetic merge commit, and after base/head changes. Verify protected-file diffs manually and inspect the exact workflow run before authorizing a merge. Unit test the GitHub CLI policy planner with mocked API responses before relying on its write mode. Exercise read-only policy verification with an authorized owner account.


## Backend CI

The independent Python matrix validates telemetry, model grouping and locale key and parameter parity. The dedicated Linux job uses the matching Home Assistant and official pytest-homeassistant releases with pinned upstream constraints. It type-checks the complete adapter and executes Config Flow, registry events, reload, unload and actual translation loading in memory. The narrowly scoped fixture warning exceptions match the tagged upstream aiohttp and backoff issues. Integration deprecation warnings remain errors. Neither job exercises a container, hardware device or production instance.

When implementing the panel, validate independent user locale versus server sidebar locale, regional fallback, core-language change, optional shared title override and reset, and repeated entry reload. Inspect that the route and command names remain stable, the sidebar contains one panel, and rapid changes or unload do not leave a stale panel or an extra subscription.


## API and first panel

CI compiles the approved TypeScript/Lit panel with Node.js 24.22.3, `npm ci`, strict independent type checking and a production Vite build. The package check compares the built JavaScript, content-hashed CSS and license notices byte-for-byte with the shipped files, verifies that the JavaScript references that single packaged stylesheet, measures JavaScript raw and compressed size, enforces the owner-approved 65,000-byte raw JavaScript budget, and verifies the frontend and catalog resources with their notices in a ZIP built from tracked integration files. There is no npm installation in Home Assistant.

Publish the entry, the referenced stylesheet and notices from the same
build; do not retain superseded CSS in the package. Synthetic fixtures
serve the versioned CSS from a path relative to the module and check
computed descendant styles, localized text and missing-stylesheet
recovery. The owner lab must verify direct entry with the official
HA route, a warm-cache upgrade, the old-tab diagnostic and full-page
reload in addition to the existing accessibility and theme checks.
See [packaged panel assets](FRONTEND.md#packaged-panel-assets).

The lock records npm registry integrity and licenses for build and runtime transitive packages. The Vite notice file identifies the actual bundled modules (Lit and three Lit modules, all BSD-3-Clause). Vite is MIT and TypeScript is Apache-2.0. Optional build binaries and their licenses are recorded in the lock; they are outside the bundled runtime. See [stable frontend pins](https://github.com/home-assistant/frontend/blob/20261125.4/package.json).

Manual browser validation remains required for keyboard dialogue focus, mobile navigation, screen readers, contrast and themes, RTL, and the behavior of an active view during language change and reload. The first panel reads the title on setup/reload. The browser test for a future automatic refresh should verify continuity before enabling that change.

Use the [isolated validation checklist](VALIDATION.md) for the Container and browser evidence. Automated pagination regressions use an authenticated Core fixture with a two-item page, mixed permissions and a live transition into the low-battery result.

### Owner-reported local panel baseline

The owner reported successful installation, discovery, Spanish sidebar registration, card and table rendering, name search and sort, low filtering, and opening device details in a Rancher Desktop Home Assistant Container test environment. The exact runtime version, image digest and architecture and visual evidence for the revised panel are not recorded. On the next local review, verify live updates, restart persistence, theme and mobile behavior, keyboard focus and Escape in dialogs, accessibility, and logs. Verify search clearing, draft filter discard, zero percentages, binary and ambiguous readings, and browser-local preference restoration.

The Core fixture for a shared device exercises percentage and binary readings as one set, including 90% with a low binary signal, 12%, 4%, 0%, partial data and an unknown percentage. The authenticated inventory fixture covers authorized attention counts across pagination and filters. Visual proportions, dialog scrolling, keyboard focus and the manual mixed-source case remain isolated browser checks.

See [Home Assistant compatibility and maintenance](COMPATIBILITY.md) for the rolling support window, Core checks and controlled production hotfix process.


Catalog tests verify the pinned data hashes, schema assertions, qualifiers, ambiguity and no-op updates. Core fixtures cover write permissions, conflict detection, per-set separation, reload and independent manual values. Synthetic browser checks exercise the detail modal, default/individual visibility, prefill, cancel, save/retry, and restoring automatic values.

### External resources and laboratory fixes

Run the existing grouping, localization and preference-switch HTML fixtures against
the shipped panel JavaScript with synthetic inventory responses. The switch
fixture measures row starts and switch end coordinates at 280 and 480 CSS pixels
in both text directions, wraps a long label and checks single activation.
The localization fixture controls fetch responses to exercise requested locale,
fallback, cache, failure, retry, stale responses, invalid tags and dual plurals.
The quality suite verifies unique keys, placeholders and packaged locale files.
Repeat accessibility and entity state localization checks in the isolated
Home Assistant lab. Exercise legacy partial data, orphan reassociation,
duplicate names across pages, partial saves and explicit restores.

## Reproducing existing synthetic browser fixtures

With explicit execution authorization, serve the repository root over loopback using an existing static server (for example `python -m http.server 8765 --bind 127.0.0.1` from the root). Open each URL in Chromium: `/frontend/tests/grouping.html`, `/frontend/tests/lab-corrections.html`, `/frontend/tests/localization.html`, `/frontend/tests/preference-switches.html`. Use the shipped bundle at the exact checked-out SHA; inspect fixture output and console for failures, and stop the server afterwards. These fixtures simulate HA messages, not actual HA. Record SHA, browser version, OS, server command, fixture URL, displayed result, console errors and any skipped cases. Do not infer missing historical browser versions or results. CI currently checks types/build/package, not these HTML fixtures. No new dependency or workflow is required for this procedure.

The [validation tooling](VALIDATION_TOOLING.md) owns the report contract. Synthetic fixtures map UX-001 to preference-switches.html, UX-011/FUNC-001/FUNC-002/FUNC-003 to lab-corrections.html and language infrastructure to localization.html. Native I18N-001 behavior and broader real-lab evidence remain separate.

## First Ubuntu/WSL2 coverage baseline

Owner run `e91c4dc1d3a94ea9af71b65c82bf9b0e` on
`f1f68e40c66a237ec7d1c1bc5be80bae405ab87a` (Ubuntu 26.04.1 LTS x86_64 on
WSL2, Python 3.14.4 and Core 2026.12.0). Both Python suites and combined
coverage passed; the full run failed Ruff and independent Mypy. This is
a measured baseline, with no new gate.

| Scope | Lines | Branches |
| --- | ---: | ---: |
| Integration | 866/945 | 264/332 |
| Development tooling | 541/817 | 188/334 |
| ConfigFlow | 11/11 | 2/2 |
| Integration module | Lines | Branches |
| `__init__.py` | 37/42 | 0/2 |
| `actions.py` | 40/49 | 12/18 |
| `battery_catalog.py` | 96/102 | 34/40 |
| `config_flow.py` | 11/11 | 2/2 |
| `const.py` | 4/4 | 0/0 |
| `discovery.py` | 94/95 | 37/38 |
| `manager.py` | 276/307 | 86/118 |
| `panel.py` | 20/20 | 0/0 |
| `websocket.py` | 288/315 | 93/114 |

Review uncovered behavior in authorization, persistence, actions and
WebSocket separately. TypeScript source coverage is still pending.

## Ubuntu/WSL2 coverage at d780447

Owner run `4df3b8c89e65402099e8fc6bb30139e9` at
`d780447e9898068d6857766859b903ecc678be65` passed coverage while the full
run failed lint and independent typing. See [STATUS](STATUS.md#owner-validation-of-d780447).

| Scope | Lines | Branches |
| --- | ---: | ---: |
| Integration | 866/945 | 264/332 |
| Development tooling | 648/945 | 227/384 |
| ConfigFlow | 11/11 | 2/2 |

Integration and ConfigFlow matched the previous baseline. Development
tooling previously measured 541/817 lines and 188/334 branches.
`__init__.py`, `actions.py`, `battery_catalog.py`, `manager.py`, and
`websocket.py` remain below the informative module objective. Risk-based
coverage review and TypeScript source coverage remain pending. No new gate
or product test expansion was introduced.

## Ubuntu/WSL2 coverage at a7628da

Owner run `3bd7df5cb6a44929b775db5d2cb15c20` passed on clean
`a7628dac1dbab796b0cbe2686605b9f25eb6da2e`.

| Scope | Lines | Branches |
| --- | ---: | ---: |
| Integration | 866/945 | 264/332 |
| Development tooling | 658/962 | 232/392 |
| ConfigFlow | 11/11 | 2/2 |

`__init__.py`, `actions.py`, `battery_catalog.py`, `manager.py` and
`websocket.py` are below the existing informative module objective.
Manager and WebSocket account for 58 of 79 uncovered integration lines.
Risk-based coverage review and TypeScript source coverage remain pending.
No new coverage gate applies.

# Project status — current recovery entry point

**Source of truth:** inspect the named branch HEAD and its matching CI; the links below are fixed evidence, not a claim that no newer commit exists. For agent resume see [AGENTS.md](../AGENTS.md) and the [branch handover](../.agent/HANDOVER.md) when `.agent/` exists. Permanent documents must remain usable without `.agent/` after authorized transfer.

**Latest independently verified functional checkpoint:** `667d289316d572296d7bdfc3a537000a3a5e96d4` on `feature/initial-integration` (2026-12-06), [CI 47677276383](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383): seven successful jobs (Core, frontend, Windows/Linux/macOS quality, branch policy, foundation gate). Documentation-only continuity commits may follow; verify their own CI. At that checkpoint, `main` and `develop` remained foundation-only at `f11d674d63ccaa071ee34323a820a29c2ff148e1`. Recheck before making claims about current heads.

| Area | State and evidence boundary |
| --- | --- |
| ConfigFlow, discovery, assignments, live authorized inventory, grouping, filters and panel | Implemented; Core/CI and synthetic browser tests; latest real-HA acceptance pending |
| Frontend presentation and accessibility | Owner previously confirmed grouping retention and full-row detail activation in an isolated lab. UX-001 switch alignment has synthetic LTR/RTL/long-label checks, **owner acceptance pending**; themes, keyboard/screen reader and real navigation remain lab gates |
| Offline Battery Notes catalog, joint automatic/custom type/quantity, orphan overrides, shared custom battery names and contextual information | Implemented and covered by Core/synthetic checks; physical device matches, orphan reassociation, legacy partial persistence and real storage need lab evidence |
| Panel translations | EN/ES JSON loaded on demand, localized per individual user; native flow/action translations remain. Sidebar title uses server language. Full official HA locales, linguistic review and actual language-change lab evidence pending; see [ADR-0013](adr/0013-panel-localization.md) |
| JavaScript budget | Final reported CI artifact **61,798 B raw / 19,720 B gzip**, cap **65,000 B raw**, margin **3,202 B**; local locale JSON resources outside JS |
| Native `device_battery_manager.get_batteries` | Authenticated response action with read-permission projection, confirmed sets and pending readings separate; in-memory Core tests. Unattended calls with no user fail closed |
| Native unattended attention trigger, global event and three Blueprints | **Blocked, not implemented**, pending owner-approved secure principal/scope/revocation model; see [AUTOMATIONS](AUTOMATIONS.md) |
| Inclusion of manual devices, attribute/source mappings, notification policy | Planned separately; not implemented |
| Compatibility | Matrix/workflows prepared but not activated; exact Core 2026.10.4 fixture still pending; declared minimum 2026.12.0 unchanged; technical floor not independently established |
| Initial merge, Marketplace, release, production | Not authorized; real HA and owner gates remain |

**Current priority:** preserve a self-contained repository/branch recovery path and independently test a context-free resume. A generic "resume repo X, branch Y" request does **not** authorize implementation or promotion. Next seek owner lab acceptance for the latest candidate, then separately resolve the unattended authorization design and complete all supported locales **before** the intended prolonged functional-development pause. See [Roadmap](ROADMAP.md), [Testing](TESTING.md), [Validation](VALIDATION.md) and [Traceability](TRACEABILITY.md).

**Evidence and limitations:** Codex reported 40 quality tests per platform, 12 Core in-memory tests, strict frontend compilation and synthetic Chromium scenarios. The seven GitHub jobs were checked separately, but the latest functionality was **not** independently exercised in real Home Assistant. The previous [focused documentation audit](VALIDATION.md#independent-documentation-audit--2026-12-06) found the former document set suitable; it does not certify the newer code or this continuity correction. Permanent knowledge transfer, a fresh cold-resume test and the final post-`.agent/` tree review remain pending. No new dependencies, protected-branch changes, maintenance schedules or production changes are authorized by this status page.

**Quality deliverable:** `quality_scale.yaml` required by Quality is not present at the audited checkpoint; prepare and verify applicable rule evidence in a separately authorized implementation increment before applicable promotion/stable gates. P0 audit of 4b4d405 was favorable with conditions; documentary corrections are recorded in Validation, documentary closure confirmed by the owner.

P0 documentary recovery is closed. Actual interruption recovery and final continuity transfer remain pending. The current development-only validation infrastructure is prepared for programmer execution and publication review; see [Validation tooling](VALIDATION_TOOLING.md).

At a7381a2 the owner completed native Windows preparation with Git 2.56.1,
Python 3.14.10, Node 24.22.3/npm 11.19.1, exact Core and fixture 2026.12.0,
and Chromium v1255. The first negative run ae977158f9b94c08959c2f318eb84e66
exited 1 but produced malformed JUnit and zero counted tests. It did not
verify the deliberate failure. The correction awaits a programmer-run
self-test. Ordinary suites, coverage and real E2E are still unverified.

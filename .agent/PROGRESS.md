# Progress

**Historical chronological record — not current instructions.** Use HANDOVER and STATUS first. Earlier caps (45,000/60,000), scope, pause directives and permissions may be superseded. Current cap is 65,000. Search headings for planning, technical preparation, backend, WebSocket/panel, isolated validation, validation cost, first panel, visual proposal, grouping, approved design, documentation audits, localization and published checkpoints. Read only relevant sections.

## Planning checkpoint · 2026-12-05

- Read AGENTS.md, all eight docs, repository policies and all tracked foundation configuration, workflow, scripts, tests and Compose files at f11d674d63ccaa071ee34323a820a29c2ff148e1. Main and develop were identical at that commit. Created feature/initial-integration from it after checking the branch list. Only these three tracking files are in the checkpoint commit.
- GitHub Foundation CI runs 47572779376 (main) and 47572907075 (develop) completed successfully, including quality, branch-policy and quality-gate. The two pytest cases check documentation and license only. Runtime, real installation, local tests and container checks have not run. No releases listed.
- Active [main](https://github.com/jpg-homeassistant/ha-battery-manager/rules/28834740) and [develop](https://github.com/jpg-homeassistant/ha-battery-manager/rules/28834741) Rulesets enforce PRs, resolved conversations, strict quality-gate (Actions app 15368), deletion and non-fast-forward protection. Main allows merge commits, develop allows squash and requires linear history. Review count is zero. [Tags](https://github.com/jpg-homeassistant/ha-battery-manager/rules/28834742) applies to v* and restricts updates and deletion. Connector shows empty bypass lists; verify visibility with authorized owner access. Main source restriction and final .agent exclusion are workflow checks. Review workflow change protection and Dependabot branch policy before finalizing CI. No administrative changes made.
- Latest stable Core is [2026.12.0](https://github.com/home-assistant/core/releases/tag/2026.12.0). [Minimum Python](https://github.com/home-assistant/core/blob/2026.12.0/pyproject.toml) is 3.14.2. [Builder](https://github.com/home-assistant/core/blob/2026.12.0/.github/workflows/builder.yml) builds amd64 and aarch64 and selects base 2026.10.3. [Tagged base source](https://github.com/home-assistant/docker-base/blob/2026.10.3/python/3.14/Dockerfile) specifies 3.14.10, matching Core .python-version. Record actual image digest and interpreter in later tests. [Constraints](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/package_constraints.txt) include aiohttp 3.14.5 and frontend 20261125.4. Foundation Python 3.11 and current tool pins are provisional.
- Reviewed stable tagged config-entry, event, Store, custom-panel, translation, Matter, Recorder, persistent-notification and Marketplace source. Documented custom panel uses async_register_panel and async_register_static_paths. Matter supports battery replacement description and quantity when exposed. Recorder provides recorder.get_history. Persistent notification exposes async_register_callback and create/dismiss; validate startup reconciliation with public APIs before notification work. Confirm complete registry lifecycle and authorization contracts during design.
- [Marketplace guide](https://contributors.home-assistant.io/marketplace/guides/integrations/) and [validation](https://contributors.home-assistant.io/marketplace/reference/validation/) confirm custom_components layout, custom manifest/version, root hacs.json and HACS action plus Hassfest before catalog submission. [Quality rules](https://contributors.home-assistant.io/core/quality-scale/rules/) apply through Platinum by evidence. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA and native HA translations apply. [Stable frontend locale metadata](https://github.com/home-assistant/frontend/blob/20261125.4/src/translations/translationMetadata.json) contains 65 locale keys, including four RTL locales.
- Blocking decision: [another integration](https://github.com/danielr0815/battery-manager-ha/blob/HEAD/custom_components/battery_manager/manifest.json) declares both battery_manager and Battery Manager, despite no built-in domain at the stable Core tag. Recommend approving a distinct domain before implementing any manifest, storage or entry. Check catalog and other custom integrations when selecting it.
- Reviewed all research project repository metadata. Battery Notes has an MIT license and a JSON catalog with optional quantity. Battery States, Battery State Card, Battery Arsenal, System Hub and Battery Monitor are design references. juju35/ha-battery-monitor is archived. Source reuse and dataset provenance review remain pending until an exact revision is selected. No reused code or data.
- Compose is loopback-only with a named test volume and exact tag required in .env; currently no integration mount/fixtures. It cannot provide OS validation. No shell project commands, software installs, test execution or container operations performed.


## Technical preparation checkpoint · 2026-12-05

- Verified branch baseline 704b836e219dcace95248b862b62190ff2c4fc51 and unchanged permanent branch tips f11d674d63ccaa071ee34323a820a29c2ff148e1. Previous branch CI 47574774280 passed all three jobs. No local project commands were authorized.
- Owner approved Device Battery Manager, domain device_battery_manager and English/Spanish initial validation. Core 2026.12.0 has no matching component, and Marketplace slug/catalog and public GitHub searches found no matching HA integration. A mobile product shares the name outside Home Assistant. The approved domain replaces the historical collision above.
- Stable frontend panel title is global and looks up only a core panel key. No public per-user sidebar translation path was identified. The proposed fixed English sidebar label needs owner approval. English/Spanish per-user strings inside the panel remain in scope.
- Prepared Python 3.14.10 and Core tool pins, hosted Linux/Windows/macOS CI, strict warning handling, full upstream action SHAs, and an exact merge-parent check. Local installs, WSL2, Docker and real HA are pending. Node 24.22.3 is the frontend reference; build dependencies await approval.
- Prepared docs/GITHUB_POLICY.md and the read-only-by-default policy script for the proposed sole main strict-flag change. Existing protections were inspected and remain active. Current check identity does not secure mutable workflow/script definitions, and loose checks do not close concurrent base-change races. Require serialized owner verification; consider independently enforced workflow and merge queue if needed.
- Minimum installable design, planned fixtures and acceptance cases are documented. Functional implementation begins after owner checkpoint review. No real installation, administrative writes, merges or publication performed.

- Preparation commit 51a5b1a2e47859a9910909eefc765469e326eccb ran Foundation CI 47576682168. The push branch-policy check passed. The first matrix run failed because Mypy mapped the tested policy script to two module names. Enabled explicit package bases and submitted a fresh run; inspect its result for the latest evidence.

- Mypy passed after the explicit package-base fix in f79519855d0443141c025866a179955b8b02720c. CI 47576763646 then found that the policy update reordered the Ruleset list despite changing only one flag semantically. Commit c4a79ff14ab4a0c2fdb73c865117e7a5a037d372 preserves the original ordering in the write payload and normalizes only for comparison. Follow run 47576832544 and the latest branch push before claiming success. The policy tests use a mocked API and never call GitHub CLI or change administration.


## Backend increment · 2026-12-05

- Verified the previous checkpoint head 8a287d67eda8d98d092ad08ffea932c23d993916, successful CI 47576873094, and protected permanent branch tips f11d674. Used only the remote feature branch for work. Local repository status and installation were not checked.
- The owner approved functional development and pytest-homeassistant 2026.12.0 in isolated GitHub Actions only. Independent unit tests cover grouping, edge states and translation parity. The dedicated job uses Core 2026.12.0 and requires actual in-memory fixture tests and strict integration typing.
- Implemented native Config Flow, typed entry and unload hooks, registry-based discovery, targeted state observation, conservative grouping, source rename continuity and a model for separate sets. Defer Store until settings need persistence and defer HTTP/WebSocket until the panel increment.
- Sidebar: stable frontend sources confirm the per-user sidebar lookup is limited to core panel keys. The public custom panel API can register one title resolved using the server language and the backend translation helper. English and Spanish sidebar strings are available. Admin override is a later option if needed. No sidebar has been registered in this increment.

- Backend commit db15dbbb6658b2554659eac3bf505ebc7680b7e1 started CI 47579077205. The pinned HA test environment installed successfully and strict backend typing passed. Ruff found one Config Flow formatting mismatch. The official fixture plugin stopped during import on Core's aiohttp subclass deprecation. Applied the same narrowly scoped warning exceptions as tagged Core for the isolated fixture job and kept all other deprecations fatal. Also guarded registry rebuilds from already-queued callbacks after unload.

- CI 47579256546 confirmed Ruff formatting and strict HA adapter typing. The dependency-free matrix followed HA adapters without Core installed. The fixture job then hit the documented respx plugin startup conflict with Core's httpx alias. Isolated import-following for the two adapter modules in the dependency-free suite while keeping the full backend explicit in its strict job. Adopted the official pytest-homeassistant startup option to disable only the independent respx plugin.
- Reviewed Vehicle Panel's public panel registration and fallback approach. Documented a server-language default, one native language-change listener, fixed technical route, possible Options Flow override, and refresh/reload tests. No third-party code or translation dictionary was copied.

- CI 47579431725 passed the independent matrix and strict typed HA adapter checks. Fixture startup found the known backoff asyncio.iscoroutinefunction deprecation. Added the matching upstream module/message exceptions only to the fixture job. Added a fixture check that Core resolves both sidebar title resources before any future panel work.

- CI 47579588513 on 1a2ac1dd6b470e827f1de9127b2ffd311d439e54 passed the independent matrix (27 tests per platform), strict backend typing and 3 official in-memory HA fixture tests: singleton Config Flow, English/Spanish sidebar resource loading, and discovery/event/rename/removal/reload/unload behavior. No local execution, real installation, performance, accessibility or PR-merge validation. The final docs-only checkpoint records this evidence. Verify the newest push separately.

## WebSocket and panel increment · 2026-12-06

- Verified backend checkpoint 0e4cd4c and CI 47579743804, with protected main/develop unchanged at f11d674. Implementing on the existing remote feature branch. Added Critical Evaluation of External References to AGENTS.md.
- Owner approved Vite 8.3.8, TypeScript 6.0.3 and Lit 3.3.3 in GitHub Actions only. They match stable frontend 20261125.4. Bootstrap the npm lock in Actions, then use npm ci and independent type/production build gates. Review and retain runtime notices.

- CI 47580866227 generated the npm lock in isolated Actions. It also exposed static typing and fixture-helper integration issues in the first WebSocket commit. The next revision locks the npm dependency graph, builds a production Lit bundle in CI and adds the first contextual assignment write path with versioned HA storage. No installation on a real HA instance.

- CI 47581224765 found that the Lit component's title helper conflicted with HTMLElement.title and flagged import formatting. Renamed the helper and added a WebSocket test for admin persistence across reload and rejection of the same write by a restricted client.

- Locked 54 npm packages including optional platform build dependencies. Registry URLs and integrity entries were checked. The production bundle includes four BSD-3-Clause Lit modules; the native Vite license report is shipped with it. Successful frontend builds independently type-checked and built the bundle. Added package comparison and byte budget to the required gate.
- CI 47581387234 passed frontend and the independent Python matrix but the native authenticated test needed a real fixture client identifier. Matched the official refresh-token API and added native panel setup/reload/removal coverage. Browser remount and active title refresh are deferred pending browser validation.

- CI 47581729071 confirmed the shipped JavaScript and notices matched the rebuild before detecting that the zipfile CLI flattened member paths. Switched packaging to preserve tracked relative paths. Added localized plural selection through Intl.PluralRules, a narrow-screen link back to Home Assistant and native device/area update assertions. The resulting frontend changes require regenerating the checked-in bundle in CI.

- CI 47581729071 ran six native HA tests successfully, including restricted authorization, assignment storage across reload, disconnect cleanup, and sidebar registration/reload/removal. Existing aiohttp NotAppKeyWarning instances originated in Core. Captured the newer plural-aware bundle from the successful Vite compile in run 47581858706. The final package and all tests must pass on the current head independently. Browser, OS/Container hardware and formal accessibility/performance validation remain outstanding.

## Isolated validation preparation

- Verified prior approved commit 71a40da and kept permanent branches untouched. Fixed page-local search, low filter, ordering and counts by querying only the authorized projection before slicing. Added authenticated multipage and live-change regression coverage.
- Traced all eight previous aiohttp warnings to three lines in tagged Core. Added a 2026.12.0 Compose plan, synthetic demo and template inputs, and a manual evidence checklist. Docker, browser, resource measurement and real installation require separate approval and are pending.

- CI 47642648838 passed seven in-memory Core tests (including the new query regression) and the existing Python matrix. The frontend compiled and the temporary bundle comparison captured the updated output. The subsequent commit restores strict package comparison against that bundle. Nine Core warnings were visible in the expanded suite, all at the same three native call sites.

## Validation cost decision

- The owner approved checkpoint 1e53d55e5361bcfd61a50587417afeceb899fef6. CI 47642831818 succeeded, including seven in-memory Core tests and the package check. Reuse this evidence without rerunning it solely for this documentation change.
- The owner deferred real validation and declined all Codex cloud execution for validation, including Docker probes, and any additional cloud resources or purchases. Preserve docs/VALIDATION.md and prefer an authorized isolated local environment separate from production. Batch future checks and keep all required merge and release gates.

## First panel review

- The owner reported successful installation and onboarding on local Home Assistant Container under Rancher Desktop, a localized Spanish sidebar title, discovery, cards/table, low filter, name search and sort, and opening device details. The exact runtime version, image digest and architecture were not supplied. Live updates, restart persistence, dark mode, mobile, accessibility and logs remain pending in that environment.
- Refined the panel and authorized server-side filtering/sorting. CI is the only authorized build environment. The installation was reported by the owner; no local or Codex cloud instance was operated.

- The standalone integration tile icon remains pending. The panel uses a generic battery icon and requires no published branding. The intermediate CI identified the typed child-device metadata restriction and test formatting, which were corrected. The bundle is generated and verified only by the authorized Actions workflow.

- CI 47647228011 verified the refined Python API with seven Core tests and packaged the first revised frontend. The last UI adjustment preserves existing selection when a contextual editor opens, hides cached source details on permission removal, and restores search focus after clearing. The last commit includes the bundle compiled in CI 47647351225. Real visual validation remains for the owner's isolated Rancher test instance.

- The consolidated panel at `22e2acb92a9946ab6797f97d025c6b6d328d9d2e` passed [CI 47650086880](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47650086880). It verified 28 quality tests, eight in-memory Core tests, strict types and distributable assets. Bundle size was 44,838 bytes raw and 15,488 bytes gzip. The owner acknowledged CI and reserved approval of the panel for manual review.
- The owner clarified the first stable scope. The specification and roadmap now record it separately from the implemented slice and deferred work. This checkpoint is documentation only, with existing CI evidence reused. The feature freeze and all real-validation restrictions remain in effect.

## Visual proposal

The owner rejected the current panel and requested visual approval before functional changes. The standalone prototype uses fictional data and no Home Assistant instance or dependencies. The described production layout was the reference because no screenshots accompanied the available request. Browser checks covered area layout, 320 and 390 CSS pixel reflow, pointer and keyboard tooltips with Escape, sorting, filters, entity add/remove, cancellation, reload persistence, inherited preferences, orphan settings and theme switching. These checks cover the prototype only.

The functional gear is gated on admin and a registry device ID. The manager rejects assignments without a device ID. Preserve that guard, allow personal presentation for readable rows, and defer orphan mappings pending explicit authorized identification of an eligible device. Scope informational selections to authorized readable entities on the existing device. Shared assignments and links belong in versioned Store data. Presentation can stay browser-local and user-scoped with stable registry identities. Existing data must migrate compatibly. Preserve the 45,000-byte budget and measure the production delta after approval.

## Card grouping prototype checkpoint

The owner approved the compact layout and per-card customization direction and requested a grouping selector before granting final implementation approval. The prototype retains area as the default, shows the area by default in other modes, and sorts status groups with critical and low first. Percentage bands use inclusive upper bounds at 20, 50, 80 and 100. Readings without a known percentage have their own group. This categorization is presentation-only and partial availability does not change severity.

Chromium checks covered independent search and filters, all four modes, decimal boundaries, the 90% low case, migrating the previous browser preference, reload persistence, mobile reflow and table access. Personalization checks covered a custom label, adding an entity while hidden, showing it later, field reordering, saved removal, cancellation, inheritance and persistence. The entity selection and its unsaved label and visibility survive further searches within the picker. No functional code or build budget changes.


## Approved design implementation

The owner authorized functional implementation of the approved prototype and the usability refinements, followed by a 60,000-byte raw frontend budget. The measurable production build remains gated by strict TypeScript, artifact parity and package tests. Local prevalidation used only the locked frontend dependencies in the isolated Codex workspace and synthetic browser messages. No local or cloud Home Assistant execution was performed.

The inventory query now groups before slicing, exposes separate authorized attention totals, and preserves independent search and multi-facet filters. Personal card settings retain stable IDs in browser storage, while shared informational associations are written to a separate versioned HA Store under administrator and entity-read checks. Source-assignment storage and battery evaluation semantics are retained.

The corrective dialog pass adopts tagged Home Assistant header conventions, protects editing drafts, and adds a personal advanced-options preference. Strict TypeScript and synthetic Chromium checks passed for navigation, focus, save failure, viewport widths and theme accent. The built bundle measures 59,932 bytes raw and 19,334 bytes gzip. Real Home Assistant navigation and visual review remain pending.

The compatibility increment prepares a read-only, SHA-resolved Core matrix, stable-window and beta discovery, native job evidence, reporting and hotfix/sync routing. See [Compatibility](../docs/COMPATIBILITY.md). Activation and Ruleset changes require separate authorization. The independently committed dialog refinement still awaits lab review.

Read-only discovery selected Core 2026.12.0, 2026.11.3 and 2026.10.4. The first two resolved exact fixture environments. Core 2026.10.4 is published but its exact pytest-homeassistant package was unavailable, so its status is pending. Main and develop both resolve to the foundation SHA and are not applicable for Core runtime validation at this checkpoint. The tagged corrective panel passed regular CI 47659464377.

The owner approved the detail/configuration direction. This checkpoint moved sorting into Filters, consolidated field controls, fixed SVG battery fill and reviewed Marketplace metadata and badge evidence. Review the built panel against real HA themes, RTL and assistive technology in the isolated lab. Compatibility activation and any installation-floor change remain separately authorized decisions.

## Documentation consolidation · 2026-12-06

Owner authorized documentation-only consolidation on a1d8b06bb4ac916925987c35f0a90eb325884a59. Permanent status, traceability, retrospective ADRs, reconciled architecture/policies and cold-read procedure added. No functional code, workflow or protected-branch changes intended. Independent context-free review and final lab acceptance remain pending. Verify resulting commit and CI before treating this checkpoint as validated.

## Independent audit follow-up · 2026-12-06

Owner authorized documentation-only corrections after the favorable conditional cold-context audit of 98a9c7d. See permanent Validation for findings and disposition. Current/future architecture and v1 persistence clarified, authorization recording and policy distinction strengthened, critical test references added. No functional or policy configuration changes. Focused independent verification, real lab acceptance and final transfer remain pending.

The focused documentary audit closed as documentarily suitable, with final tree inspection still pending. The stabilization candidate has a synthetic regression that reproduces the grouping reset on the previous bundle, corrected panel controls, and a tested authorized-inventory availability facet. See [lab and observation procedure](../docs/VALIDATION.md#stabilization-and-experimental-validation). Pause feature work after the candidate CI. Production evaluation, compatibility activation and final continuity cleanup remain separately authorized.

The owner raised the raw frontend cap to 65,000 bytes for the offline catalog increment. Data and schema are pinned from Battery Notes; overrides use a separate v1 Store per physical set without modifying assignment and information Stores. The detail modal always shows the effective type and quantity, and one optional card field is off by default. Synthetic Chromium verified prefill, persistence requests, retry, restore and inherited visibility. The candidate workflow is read-only and inactive. Pause for the existing isolated lab check and soak; no compatibility activation or production approval is implied.

## Localization, laboratory fixes and authenticated queries

- A: Checked Core 2026.12.0 and Frontend 20261125.4. Use static dictionaries for the panel; keep native integration resources. First externalization build measured 57,742 raw / 18,720 gzip. The compiled synthetic regression passed fallback, cache, recovery, stale result isolation and RTL plural handling.
- B: Joint type/quantity mode, separate orphan identity, shared labels, always-present battery information, contextual information and layout updated. UX-001 reopened by owner. Synthetic Chromium passed actual switch column alignment on both ends at 280 and 480 CSS pixels, with long text and single row activation. Grouping retention still passed.
- C: Authenticated response action uses the permission-filtered inventory. Core automation context does not carry the user identity and TriggerInfo exposes no authority. Unattended triggers and Blueprints await an approved scope and revocation model. See [automation authorization](../docs/AUTOMATIONS.md).
- Final frontend checkpoint: strict TypeScript and production build passed. Bundle is 61,798 raw / 19,720 gzip bytes, with 3,202 raw bytes of margin. Browser lab-corrections fixture passed the orphan editor, unset values, title, no-op guard, partial save and retry. Catalogue fixture now covers preservation and explicit replacement of v1 partial records.
- GitHub CI 47677109462 passed strict Core adapter typing and all 12 Core tests. A targeted browser check then caught an eager English request before Home Assistant delivers the user locale. The panel now waits for the profile. Synthetic Chromium verified one GET for exact Spanish, the native state formatter in details and settings, and the delayed-profile regression.

## Published localization, lab-correction and authenticated-action checkpoint · 2026-12-06

- Functional base `0e509e79bafcf971c0188ca2abbd38e34451a410`; published head `667d289316d572296d7bdfc3a537000a3a5e96d4`, three commits / 36 changed files. Independently verified the feature ref and [CI 47677276383](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383): all seven jobs succeeded. Main/develop were still foundation-only `f11d674d63ccaa071ee34323a820a29c2ff148e1`.
- EN/ES dictionaries loaded as local HTTP resources rather than bundled; initial externalization 57,742 raw / 18,720 gzip, final 61,798 raw / 19,720 gzip (65,000 raw cap). Native translation categories remain for flows/actions. See ADR-0013.
- Joint battery metadata editing, separate orphan persistence, shared aliases, contextual info/editor fixes, switch-alignment regression and native state formatting have synthetic Chromium and Core evidence; real owner acceptance and long-running lab checks remain pending. The owner previously verified grouping retention and click-anywhere row activation, not the new UX-001 alignment.
- `device_battery_manager.get_batteries` is user-authenticated, ACL-filtered and response-only; automation contexts without user identity fail closed. Global attention event, unattended triggers and Blueprints are blocked on an approved scope/principal/revocation design (AUTOMATIONS.md). No owner authorization to bypass access controls.
- Recovery audit at this checkpoint found a **current-state documentation defect**: HANDOVER and PLAN began with obsolete baseline directives, STATUS named a CI step already completed, ROADMAP led with an unconditional pause before approved localization work, and ARCHITECTURE still described two Stores and no orphan editing after later increments. A separate documentation-only continuity commit corrects these without changing functional code. Independently test cold resumption after this commit; self-review is not an independent audit.

## P0 consolidation after independent 4b4d405 audit

Owner authorized one documentation-only consolidation on the feature branch. Findings H-01–H-11 and dispositions are in permanent Validation. No new functional work, execution authority or standing checkpoint push policy approved. Independent follow-up and actual final-tree transfer remain pending.

## Validation infrastructure

Verified remote a21f68a and successful matching CI 47678757844. P0 documentary
recovery is closed; interrupted-execution recovery and final transfer are
separate. No testing tools installed or executed by the agent.
- Portable commands and per-run evidence layout drafted; Core warning filters
  and package byte comparisons moved out of CI YAML. Coverage combines raw
  branch datasets from both suites in one candidate run. Validation is pending
  programmer execution.
- Owner approved pinned Playwright 1.65.2/Chromium as development-only and
  full CI on permanent-branch pushes and matching PRs. Exact npm integrity
  metadata was recorded without installing tools. The browser harness reuses
  all four fixtures; the real lab path requires a separate marker and local
  auth and exercises cancellation without saving.
- Prepared controlled validation instructions, exact file handoff and a
  deliberate browser failure canary. P0 documentary closure is recorded.
  Testing tools, coverage, builds and browsers have not been run in Codex.

## Focused review after recovery push

Remote 7b672ce was independently reviewed by the owner. The correction fixes
exact browser fixture and assertion scope, targets the localized Cancel button
and guards writes in the lab, defines the validation-input fingerprint, and
rejects local-only packaging entries. The old CI is historical. No tools were
installed or validation executed for this correction. Coverage remains a
measurement without a new gate.

Owner prepared native Windows successfully at a7381a2. Negative run
ae977158f9b94c08959c2f318eb84e66 yielded malformed JUnit and no counted tests.
The correction sanitizes XML, verifies exact deliberate failure and peers,
and adds setup-all/self-test. No agent-run validation or installations.
- Static portability follow-up: report locations are repository-relative
  ASCII paths. Redirected diagnostics escape unsupported characters, and
  an optional summary-copy failure does not alter the recorded outcome.
  The focused regression has not been run.

Windows owner evidence at 0e726c4: self-test b460437cbf894398b41b22f17a1f878b
passed. Full bd5c6dbe6ec640bb80b2a15cac857987 failed on formatting, typing
and Core startup (fcntl); 44 independent and four browser cases passed.
Ubuntu/WSL2 prerequisites were prepared without project setup or validation.
- Implemented platform and runtime preflight, explicit step prerequisites,
  bounded diagnostics and distinct case/step evidence. Added isolated
  regression source. Consolidated the permanent WSL2 and cleanup guide.
  Only static inspection and Git checks performed during implementation.

- Publication checkpoint: aa29fbad5976aafd51aa55136f696b53eb7d1e28 was
  confirmed at the remote branch tip after the authorized fast-forward
  from 0e726c4. The local tree was clean and no CI run was listed for that
  SHA at the post-push check. Ubuntu/WSL2 project validation remains pending.
- Continuity review: current publication state comes from the live Git
  comparison in HANDOVER. The SHA and evidence in this log are historical.

Owner WSL2 evidence at f1f68e4: initial self-test stopped at missing
libnspr4.so; explicit Playwright system dependency installation recovered
without reinstalling project tooling. Self-test then passed; full ran 64
passing cases, covering all steps except Ruff/Mypy. Tooling consolidation
is limited to static implementation and one unpublished local commit.
- Implemented static Ruff/Mypy fixes, repeatable setup checks, browser
  readiness and bounded technical case diagnostics. Stored the measured
  coverage baseline in TESTING. Candidate remains unvalidated; no tests,
  builds, installations, package checks or CI were executed.
- Independent review of the published b6b2e53 candidate identified optional
  native dependency readiness as a follow-up. npm arbitrates the installed
  graph; Rolldown and Lightning CSS arbitrate platform/libc and load their
  bindings after the lock comparison. The partial-venv repair also covers
  a missing pyvenv.cfg. Static review only; native verification remains pending.

Owner validation of d780447 confirmed reuse in two setup-all runs on an
existing Ubuntu/WSL2 installation and a passed self-test. Full passed
76 cases and nine steps, but failed Ruff formatting and independent Mypy.
Run IDs, fingerprint and coverage are in STATUS and TESTING. The follow-up
addresses TOOL-007 through TOOL-011; local Ruff is authorized for this
increment. No suites, builds, installations, CI or push are permitted.

Owner checkpoint a7628da: setup-all reused existing tooling, self-test
passed and full passed all 11 steps and 77 cases. Run IDs and fingerprint
are recorded in STATUS and measured coverage in TESTING. The repository-only
cold start passed with a minor platform-path observation; the guide now
leads with WSL2 alone on Windows for full automation. Next priority is
owner-led isolated laboratory acceptance; interrupted-run recovery and
final continuity transfer are still open. Documentation-only follow-up;
no suites, installations, builds, CI or push.

- Owner lab run at 176064d found LAB-001: Core started on Rancher
  Desktop, but the internal-only bridge left the loopback port unpublished.
  Owner approved a dedicated non-internal bridge. The local correction
  has static review only; the owner must verify it using the same volume
  and image. LAB-002 and LAB-003 are recorded in VALIDATION.

Owner verified LAB-001 at 602ccff on Windows/Rancher Desktop. The UX increment
covers UX-011, UX-015–031 and UX-033–035 per owner scope; UX-032 is deferred.
Implement panel and authorized aggregate refinements, rebuild with existing
pinned tools if available, then preserve a single local commit.

- Completed UX implementation and shipped bundle. Strict TypeScript,
  production build, focused Ruff, translation check and synthetic Chromium
  passed. The expanded fixture executed all 30 expected assertions.
- Package verification passed using the existing helper in isolation.
  Bundle: 64,329 B raw, 20,494 B gzip, 671 B raw headroom.
- Owner evidence closes LAB-001 only for the documented setup at 602ccff.
  Core regression, real E2E and functional acceptance of this UX candidate
  remain pending. See [Validation](../docs/VALIDATION.md#consolidated-ux-candidate).

### Native panel alignment

Base e8619f14 verified locally and remotely with a clean tree. Owner full
evidence belongs to that base. Implement locally under the 65,000 B cap:
separate header and common toolbar, side-positioned modal filters retaining
Apply/Cancel/Reset, and server-grouped collapsible table sections. Preserve
existing WebSocket and preference formats. No publication authorization.

- Native alignment implemented for UX-050, UX-053 and UX-055 with public
  panel inputs and native HTML. Stable tagged HA references informed the
  layout. No backend or stored preference format changed.
- Build, strict types, package helper, panel translations, four synthetic
  fixtures at 360 px and grouping at 1,100 px passed. Final bundle was
  64,972 B raw and 20,600 B gzip. Full and real HA remain with the owner.
- Owner full evidence at e8619f14 and native candidate evidence are
  recorded separately. Pending docs reorganization is tracked in Roadmap.

## HAUI documentation preparation · 2026-12-07

Published native alignment baseline `2c7429565c808183fa99c1bd5c78db92425a783e`; static audit and documentation policy prepared externally. Owner acceptance deferred until separately authorized corrections. No new test evidence, repository writes or publication authority from this preparation. See [audit](../docs/HA_UI_COMPLIANCE.md).

## DOC-001 v3 preparation

Independent v2 review found H-01–H-10. Owner ratified HAUI, ordering and priority on 2026-12-07. External v3 preparation only; no Git writes or tests.


### HAUI corrective source, 2026-12-07

Updated the clean detached worktree from 2c74295 to the confirmed remote
a0db48c without updating other checkouts. Preliminary findings and plan
reported before edits. Source correction and six grouping assertions
prepared. No validation, build, install or lab operation performed.
The baseline artifact is untouched. The audit records fallback decisions,
static evidence and outstanding acceptance, including the sidebar contract
and size measurement. No commit or push authority.

- Focused validation: official runner failed to parse on Python 3.12.14.
  Pinned npm type check and production build passed. Output 65,420 B
  (+448 B), 420 B above cap. Stopped before publication into www,
  frontend-ci, package, translation and fixture checks.

- Final authorized round: compacted shared styles and static CSS.
  Regenerated panel.js at 64,952 B. Package helper, translation check
  and all four fixtures passed in the alternate installed environment.
  Official runtime coverage and real HA acceptance remain pending.

- Independent review corrections: restored shared styles for non-interactive
  card previews and the explicit Git recovery procedure. Rebuilt and
  checked 64,958 B raw and reran all 169 synthetic assertions. The official
  runtime, candidate CI, full WSL2 and real HA gates remain pending.


### Structural correction on df17cee

Verified clean local and remote baseline. Inspected twelve tagged
frontend references. Replaced the inventory filter draft and toolbar
selects, repaired the heading selector and moved panel padding to the
appropriate surfaces. TypeScript, Vite, package helper, translation
check and 185 synthetic assertions each at 1280 px and 320 px passed.
Raw 64,977 B, gzip 20,925 B, headroom 23 B. Candidate remains local.


### H-01/H-02 structural review on 99552c6

Verified a clean baseline and matching remote. Implemented independent
filter disclosure and count, and generation-guarded pending feedback.
Alternate frontend checks passed, including 196 assertions at each of
1280 and 320 px. Bundle 64,964 B raw, 21,000 B gzip, 36 B headroom.
Source whitespace clean; generated Lit literal flag recorded.
H-03 was left unchanged and added to owner lab verification.


### Permanent HAUI knowledge consolidation

Published 0ea2ab2 is the verified clean starting point. Recorded owner
official frontend/full WSL2 passes and separate visual rejection in
Validation. Consolidated 39 original source IDs and added two host
architecture references. Verified the pinned 20261125.4 source tree;
Devices uses ha-input-search. Built the component investigation catalog
without authorizing reuse or making runtime claims. Cold-read the
repository entry points, evidence, catalog and roadmap together.
No application changes, validation execution, lab operations or publication.


### GOV-001 evidence-first documentation

Confirmed 9f25c19 as published local and remote HEAD with direct parent
0ea2ab2 and a clean starting tree. Reconciled stale publication wording
and added the canonical evidence procedure and GOV-001 traceability.
Preserved source IDs, catalog scope and runtime validation history.
Prepared a local documentation-only diff; no execution or publication.

### HAUI-01 header and view overflow

GOV-001 is published at 1d11272. Verified exact local and remote baseline
and prepared the authorized header-only candidate. Focused alternate
type, build, package, translation and synthetic checks passed. Bundle:
64,963 B raw and 21,160 B gzip. Owner lab, commit and push remain pending
separate authorization.

### HAUI-01 publication and owner visual review

Published at `c281ba04874355ffac3746f8ee8671dda6f1ddf4`. The owner reported
improved header alignment, typography, compact view menu and icons.
Dropdown corners and item styling still diverge from native Home Assistant.
Partial visual acceptance leaves the outstanding validation gates open.
Next priority is shared dropdown styling, followed by the Devices-style
toolbar. Filters, H-03 and later visual blocks remain pending. This
documentation checkpoint adds no research or validation runs.

### Shared dropdown styling

Prepared the local candidate on published baseline `547bb3b`. The three
popovers share theme-driven styling with native behavior preserved.
Strict typing, production build, package verification and four alternate
synthetic fixtures passed. See the
[dropdown evidence](../docs/HA_UI_COMPLIANCE.md#shared-dropdown-styling-candidate)
for exact coverage and pending gates. The 64,884 B bundle retains 116 B
of headroom. Candidate review is pending. No commit or push authorized.

### Shared dropdown publication checkpoint

Recorded the owner's mobile observation as a pending HAUI-01 requirement.
Native Home and Media show the sidebar hamburger and notification
indicator. Batteries shows an underlined Home link that displaces the
title. The external contract remains unverified. Reused the focused
validation evidence for the unchanged runtime.

### HAUI-02 candidate

Verified the published shared-dropdown checkpoint at `dc09404` and
prepared the local toolbar and dropdown refinement. Alternate strict
typing, production build, package, translation and two-width synthetic
checks passed. The trusted keyboard check exposed a grouping focus
return gap, corrected using the shared dropdown handler. Evidence,
remaining gates and the owner checklist are in
[HA UI compliance](../docs/HA_UI_COMPLIANCE.md#haui-02-inventory-toolbar-and-dropdown-refinement).
No commit or publication.

### HAUI-02b candidate

Verified published HAUI-02 at `410f120` and recorded partial owner
acceptance, including the 393 × 852 CSS px wrapping discrepancy.
Prepared a local single-row mobile action toolbar and refined shared
dropdown treatment using pinned Devices evidence. Focused alternate
typing, build, package, translation and synthetic checks at 1280, 320
and 393 CSS px passed. Final bundle has 45 B raw headroom. See
[HAUI-02b evidence](../docs/HA_UI_COMPLIANCE.md#haui-02b-native-toolbar-and-dropdown-fidelity)
for exact coverage and pending gates. HAUI-01b has priority over HAUI-03.
The HAUI-04 visual findings are in the roadmap. No commit or publication.

### HAUI-02c candidate

Verified the published HAUI-02b baseline at `a158f17` and recorded partial
owner acceptance. Corrected toolbar order, control geometry and Cards
spacing. The 375 px partial-anchor regression and a touch-scroll race at
320 px drove separate vertical anchoring and viewport-fixed inline
placement for mobile toolbar menus. Alternate focused validation passed
at four widths. The production bundle has 170 B raw headroom. See
[HAUI-02c evidence](../docs/HA_UI_COMPLIANCE.md#haui-02c-toolbar-and-dropdown-viewport-containment)
for pending official and owner gates. No commit, push or subsequent
increment.

### HAUI-02c build correctness follow-up

Measured the inherited template transform against an otherwise identical
build without it. Removed the transform and the state-property allowlist.
Vite emits a local static stylesheet, which is served and verified with
the JavaScript. The new synthetic assertions verify computed descendant
styles and translated label spacing. The alternate final 375 px suite
passed after the localization harness identified the stylesheet as a
non-dictionary request. See the canonical audit for size, four-width
runtime evidence and pending official gates. No commit or publication.

### HAUI-02c two-asset contract

The owner approved separate CSS under the existing JS limit. The
stable module references the Vite content-hashed stylesheet in a
dedicated static directory. The build gate rejects an extra stale
stylesheet and verifies the module reference and archive. Missing or
unusable CSS produces a localized diagnostic with a full-page reload
action and no inventory subscription. The alternate four-width
frontend checks passed. See the [permanent contract](../docs/FRONTEND.md#packaged-panel-assets)
and audit for the deployment procedure and pending real-HA gates.
No commit or push.

### HAUI-02d candidate

Owner partially accepted published `64b886e` and rejected mobile
menu vertical placement. The 375 px probe showed that setting only
`position-anchor: auto` restored the trigger's 174 px bottom edge
from the baseline 408/497 px menu tops. The local correction adds
adjacency, flip and fallback coverage and follows the exact chip
label token fallback. Alternate four-width frontend checks passed.
See [HAUI-02d evidence](../docs/HA_UI_COMPLIANCE.md#haui-02d-owner-lab-corrections).
No commit or publication.

### HAUI-02e candidate

The owner confirmed HAUI-02d vertical placement and improved typography
but rejected the mobile viewport-centered menus. HAUI-02e reuses the
existing geometry clamp to align both mobile menus to their triggers
unless the viewport edge requires a shift. The four-width alternate
checks verify both axes and assert that the simulated fallback actually
runs. See [HAUI-02e evidence](../docs/HA_UI_COMPLIANCE.md#haui-02e-mobile-horizontal-dropdown-anchoring).
No commit or publication.

### HAUI-02e owner visual closeout

At 375 × 667 CSS px the owner visually accepted dropdown positioning on
published `0e24d55`: Grouping aligned with its trigger, partially visible
Sorting opened within the viewport, and Sorting worked after horizontal
toolbar scrolling. Broader acceptance gates remain open. Next priority is
HAUI-01b, then HAUI-03 and HAUI-04.

# Home Assistant compatibility and maintenance

The validation window covers the latest three monthly stable Home Assistant Core series. It describes the intended support window and does not establish install support. Each series is represented in regular testing by its latest published patch. Only an exact version and integration SHA with current evidence has been verified. Older releases can be checked manually. The technical floor, rolling validation window and declared Marketplace minimum are independent. Changing a declared floor requires owner approval. If there is a declared minimum, test that version before release.

The Marketplace still reads the repository’s technical `hacs.json` format. Its `homeassistant` value remains `2026.12.0`, so earlier series are validation targets outside the declared installation range. The technical floor is unestablished. Core 2026.10.4 remains pending without its exact test fixture. The owner can retain the floor and evaluate older versions experimentally, or authorize a lower floor once the exact version and intended range have sufficient evidence. Device Battery Manager is not listed in the Marketplace catalog.

## Sources and evidence

[Published Core releases](https://github.com/home-assistant/core/releases) identify actual Core tags, including prereleases. The [official stable channel](https://version.home-assistant.io/stable.json) and [beta channel](https://version.home-assistant.io/beta.json) describe distribution channels and do not provide the historical patch catalog. The channel endpoints returned HTTP 403 from the development workspace. For each Core tag, read its pinned Python version and constraints from the resolved commit. Check [Home Assistant](https://pypi.org/project/homeassistant/) and [pytest-homeassistant](https://pypi.org/project/pytest-homeassistant/) separately, require the fixture to depend on the exact selected Core version, then assert both installed versions. Published Core and fixture availability may differ. The tagged suite exercises actual Core using [Home Assistant testing conventions](https://developers.home-assistant.io/docs/development_testing/).

The compatibility suite is level 1 evidence for Core integration lifecycle, registry, permission and panel-resource contracts represented in the target reference's tests. The regular CI frontend job is level 2 evidence for build, strict types and distributable asset integrity. Any browser tests using synthetic messages are also level 2, even if they exercise real UI code. Level 3 is the isolated lab with the real Home Assistant frontend, browser and platform. Record limitations using [validation](VALIDATION.md). Historical references without an installable integration or their own Core test suite are not verifiable here.

## Run checks after activation

In Actions, select **Home Assistant Compatibility**, then **Run workflow**. Keep the workflow branch on the trusted default. Use **target** to select both permanent branches, one permanent branch, or **ref** with **target_ref** set to a branch, tag or SHA. When a branch and tag have the same name, qualify the reference as `heads/branch` or `tags/tag`. **core_selection** accepts `window`, `stable`, `beta`, `minimum` or `exact`. Set **core_version** only for exact published Core versions. Inputs are resolved before starting any child jobs. Manual runs ignore prior successful evidence.

```sh
gh workflow run compatibility.yml --ref main -f target=both -f core_selection=window
gh workflow run compatibility.yml --ref main -f target=develop -f core_selection=beta
gh workflow run compatibility.yml --ref main -f target=ref -f target_ref=feature/initial-integration -f core_selection=exact -f core_version=2026.12.0
```

The daily run at 07:37 UTC examines both branch tips, the stable window and the next published beta, if any. An explicit beta request selects the latest published beta even if stable has superseded it. Beta results are preventive and independent of stable promotion gates. Manual runs can overlap the schedule without cancellation. Same-SHA targets in a single run share equivalent work and still receive separate report rows. The daily scheduler reuses exact successful suite steps from up to 35 recent scheduled runs on the trusted default branch. Identity includes target SHA, exact Core and fixture, pinned Python and Core constraints revision, runner label and workflow/planner digest. Reuse cites the prior job URL. Missing history causes a fresh check and runner-image drift under the same hosted label can warrant a manual rerun. No package cache is used as evidence.

A steady daily run normally plans zero new Core jobs. A new patch or beta with two distinct eligible branch tips normally adds two jobs. New tips or lost history can yield up to eight jobs if a beta exists. Each job is Linux-only, limited to 20 minutes, with at most four concurrent matrix jobs per run. These are configuration bounds, not measured minutes. The frontend is built by normal CI once per source change instead of per Core version.

The run summary and JSON artifact identify requested refs, exact SHAs, Core, Python, fixture, runner, timestamp, suite, run and evidence links. Actual dependencies and warnings are in the linked job logs. A failed executed suite is a test failure to investigate, not proof of an incompatibility. Missing exact packages are pending. Failed setup, unavailable APIs and a suite that did not run are infrastructure errors. A negative stable release gate is blocking; beta is not part of that gate. An owner should triage the failing test, compare the affected stable and development SHAs, and search existing Issues before manually recording a confirmed or suspected regression. Include the version and job URL, production impact and investigation status. Beta findings are preventive. Automatic Issue writes and closing are deferred.

## Hotfix and propagation

1. Reproduce the failure on the exact published stable SHA. Request owner authorization before creating `hotfix/*` directly from the current `main` tip. If the published SHA differs from that tip, confirm the release baseline with the owner before branching.
2. Keep the correction minimal, add a regression test when possible and validate the offending release, the stable window and the declared minimum. Use a same-repository PR to `main` and review the diff for development changes. CI requires the current base to be an ancestor of the proposed hotfix, a nonempty linear correction and no commits shared with the development-only history. Topology does not detect equivalent cherry-picks or unrelated semantics. The owner reviews both.
3. After separate approval, merge with a merge commit and publish a SemVer patch from `main` under the normal release process. Prepare a `sync/*` branch from `develop`, cherry-pick or adapt the fix and tests, or document equivalent existing behavior. Recheck compatibility and obtain approval for a squash PR to `develop`. No workflow creates branches, merges, tags or publishes.
4. Retain the release record and exact evidence. Reassess known incompatibilities before moving the declared floor.

## Activation and controls

This checkpoint does not activate the schedule or manual dispatch. The workflow must exist on the default branch. The current permanent refs do not yet contain a functional integration. The PR planner and report use base-commit scripts, so the first adoption needs a separately reviewed bootstrap before requiring this check.

After owner-approved promotion of the trusted workflow, confirm both permanent refs are eligible and dispatch an exact stable test and a stable-window run. Verify genuine job metadata, artifact and aggregate status. Check a controlled same-repository draft PR targeting main, without merging it for validation. Retain the required GitHub Actions `quality-gate` on both branches. Once the new check develops evidence, request approval to add the stable `compatibility-gate` context from GitHub Actions (app 15368) to the `main-protection` required checks. Keep `develop`'s current linear squash policy, main's merge-commit policy, required discussion resolution, force-push/deletion protections and disabled auto-merge. The effective branch Rulesets currently require zero approving reviews. To make the owner approval policy enforceable, separately approve adding an owner review requirement or a suitable required owner-review mechanism where available. A solo owner cannot approve their own PR using GitHub's built-in reviewer enforcement. Confirm the eligible reviewer arrangement before applying a rule. No current Ruleset snapshot is changed by this increment.

Keep main's current strict check during activation. Revisit the previously proposed loose check only through its existing authorization procedure if normal promotion requires it. Confirm the required trusted workflow capability separately if stronger organization-level enforcement is needed. The check runs on ready and draft PR events without path filters or automatic beta gating. Repository administrators should independently review any workflow or test changes. Resolve code refs at plan time and check out only exact SHAs for the isolated read-only matrix. Planner and reporter use GitHub job metadata and do not consume test-generated artifacts.

References: [GitHub schedule and dispatch](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [GitHub Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets), [GitHub Actions Jobs API](https://docs.github.com/en/rest/actions/workflow-jobs), [Marketplace repository metadata](https://contributors.home-assistant.io/marketplace/reference/hacs-json/).


## README indicators

Only CI, HA Stable, HA Compatibility and HA Beta are planned. Until the workflows are active on `main` and give trustworthy evidence for the current SHA, the README links here instead of displaying badge images.

| Badge | Required evidence | Current status |
| --- | --- | --- |
| CI | Product Foundation CI push on the current main SHA, including build, tests and integrity | Deferred. The native main badge is green for foundation-only run 47572779376. Use the native main push badge once the product workflow is active and verified. |
| HA Stable | Successful exact latest stable Core suite for the current main SHA | Deferred |
| HA Compatibility | Successful exact representative for each of the three stable series on that same SHA | Deferred |
| HA Beta | Successful exact current beta suite on that same SHA | Deferred |

A workflow-level result may be green when a row is pending, not applicable or absent. Neither it nor a successful run on another ref is evidence for an individual badge. Review exact report rows and job links instead. Selecting a trustworthy dynamic status mechanism for the three per-target badges is deferred until the report is active. No external badge service, credentials, write access or separately maintained badge jobs are needed for this checkpoint.

Pending compatibility review: verify the explicitly supported minimum
Python against tagged Core metadata and actual fixture requirements, audit
the exact dependency constraints for each selected Core revision, and
validate the declared Home Assistant minimum even when outside the rolling
window. No matrix expansion or workflow activation is implied.

## Frontend and integration upgrade resilience

Resolve the pinned frontend for each selected Core release. Review applicable [developer](https://developers.home-assistant.io/blog/) and [contributor](https://contributors.home-assistant.io/blog/) change notices, public contracts, theme hooks and migrations. Record exact evidence in [HA UI compliance](HA_UI_COMPLIANCE.md). Use COMP-001 without new schedules. Preserve the declared floor and release gates. Core and synthetic checks do not establish real frontend compatibility. Preserve backend lifecycle, persistence and authorization; never bypass security on incompatibility.

For the [two-asset panel](FRONTEND.md#packaged-panel-assets), verify the
public Core static-file and directory registration APIs, CSS MIME type,
module-relative URL and same-origin fetch under the supported frontend
and browser. Include direct entry after a fresh load, theme changes and
an upgrade with an already open tab. Confirm that a deleted old CSS
hash produces the reload diagnostic rather than loading another
version, then confirm normal operation after a full refresh. Verify
first installation of the CSS directory route after a Core restart.
Check relevant proxy and CSP settings in the owner lab.


In COMP-001, review official custom-panel and design guidance, new and
deprecated components, registration and loading changes, and theme-hook
changes across the selected stable and beta frontend versions. Record
exact pins, affected catalog entries, reuse dispositions, regressions
to rerun and required compatibility actions. Preserve historical links.
See the [source register](HA_UI_COMPLIANCE.md#official-source-register)
and [component catalog](HA_UI_COMPONENTS.md). No new monitoring, workflow
activation or schedule is authorized.


Through COMP-001, reassess affected claims when an upstream version,
contract, source URL or implementation path changes. Preserve historical
evidence with its original version and scope. Use the
[evidence vocabulary](RESEARCH.md#claim-statuses) for the new context.

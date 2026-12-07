# Project status — current recovery entry point

**Source of truth:** inspect the named branch HEAD and its matching CI; the links below are fixed evidence, not a claim that no newer commit exists. For agent resume see [AGENTS.md](../AGENTS.md) and the [branch handover](../.agent/HANDOVER.md) when `.agent/` exists. Permanent documents must remain usable without `.agent/` after authorized transfer.

**Latest independently verified functional checkpoint:** `667d289316d572296d7bdfc3a537000a3a5e96d4` on `feature/initial-integration` (2026-12-06), [CI 47677276383](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383): seven successful jobs (Core, frontend, Windows/Linux/macOS quality, branch policy, foundation gate). Documentation-only continuity commits may follow; verify their own CI. At that checkpoint, `main` and `develop` remained foundation-only at `f11d674d63ccaa071ee34323a820a29c2ff148e1`. Recheck before making claims about current heads.

| Area | State and evidence boundary |
| --- | --- |
| ConfigFlow, discovery, assignments, live authorized inventory, grouping, filters and panel | Implemented; Core/CI and synthetic browser tests; latest real-HA acceptance pending |
| Frontend presentation and accessibility | Owner previously confirmed grouping retention and full-row detail activation in an isolated lab. UX-001 switch alignment has synthetic LTR/RTL/long-label checks, **owner acceptance pending**; themes, keyboard/screen reader and real navigation remain lab gates |
| Offline Battery Notes catalog, joint automatic/custom type/quantity, orphan overrides, shared custom battery names and contextual information | Implemented and covered by Core/synthetic checks; physical device matches, orphan reassociation, legacy partial persistence and real storage need lab evidence |
| Panel translations | EN/ES JSON loaded on demand, localized per individual user; native flow/action translations remain. Sidebar title uses server language. Full official HA locales, linguistic review and actual language-change lab evidence pending; see [ADR-0013](adr/0013-panel-localization.md) |
| JavaScript budget | Published HAUI-02e runtime 0e24d55: **57,535 B raw / 19,422 B gzip**, cap **65,000 B raw**, margin **7,465 B**; earlier HAUI-01 runtime c281ba0: **64,963 B raw / 21,160 B gzip**, cap **65,000 B raw**, margin **37 B**; prior 0ea2ab2: 64,964 B raw / 21,000 B gzip; historical CI artifact at 667d289: 61,798 B raw / 19,720 B gzip, margin 3,202 B; local locale JSON resources outside JS |
| Native `device_battery_manager.get_batteries` | Authenticated response action with read-permission projection, confirmed sets and pending readings separate; in-memory Core tests. Unattended calls with no user fail closed |
| Native unattended attention trigger, global event and three Blueprints | **Blocked, not implemented**, pending owner-approved secure principal/scope/revocation model; see [AUTOMATIONS](AUTOMATIONS.md) |
| Inclusion of manual devices, attribute/source mappings, notification policy | Planned separately; not implemented |
| Compatibility | Matrix/workflows prepared but not activated; exact Core 2026.10.4 fixture still pending; declared minimum 2026.12.0 unchanged; technical floor not independently established |
| Initial merge, Marketplace, release, production | Not authorized; real HA and owner gates remain |

**Current priority.** HAUI-01b native mobile sidebar navigation comes
next, followed by HAUI-03 and HAUI-04. The owner visually accepted
dropdown positioning on published HAUI-02e `0e24d55` at 375 × 667 CSS px.
Earlier [HAUI-01 findings](HA_UI_COMPLIANCE.md#haui-01-header-and-view-overflow)
and broader functional and compatibility gates remain tracked.
See the [HAUI-02e audit](HA_UI_COMPLIANCE.md#haui-02e-mobile-horizontal-dropdown-anchoring)
and [roadmap](ROADMAP.md#ha-ui-work-sequence).

Published runtime `0ea2ab292893fc35aeb220719e77d58b849f5ba2` implements
H-01/H-02 and passed the owner's official frontend and full WSL2 runs.
The owner rejected visual acceptance of that earlier runtime. Official
frontend, matching CI and full WSL2 evidence for HAUI-01 remain pending,
along with H-03 and the remaining real-HA acceptance checks. See
[historical validation and findings](VALIDATION.md#owner-validation-of-0ea2ab2)
and the [component catalog](HA_UI_COMPONENTS.md).

**Evidence and limitations:** Codex reported 40 quality tests per platform, 12 Core in-memory tests, strict frontend compilation and synthetic Chromium scenarios. The seven GitHub jobs were checked separately, but the latest functionality was **not** independently exercised in real Home Assistant. The previous [focused documentation audit](VALIDATION.md#independent-documentation-audit--2026-12-06) found the former document set suitable; it does not certify the newer code or this continuity correction. Permanent knowledge transfer, actual interrupted-execution recovery and the final post-`.agent/` tree review remain pending. No new dependencies, protected-branch changes, maintenance schedules or production changes are authorized by this status page.

**Quality deliverable:** `quality_scale.yaml` now exists in the integration.
The historical P0 review predated that file; documentary closure was
confirmed and does not establish practical recovery or tool validation.

**Verified tooling publication checkpoint:** `aa29fbad5976aafd51aa55136f696b53eb7d1e28`
was confirmed at the remote tip after its authorized fast-forward push.
This SHA records a checked publication event. The later owner validation
of the successor checkout is recorded below. Determine live publication state by
comparing `git rev-parse HEAD` with
`git ls-remote --exit-code origin refs/heads/feature/initial-integration`,
and check the working tree separately. Each future push requires explicit
authorization for the exact candidate and branch.

**Historical Windows tooling evidence:** `0e726c46bcc54d28af5a0af237b2641863dd5894`.
Owner Windows x64 evidence uses Python 3.14.10, Node.js 24.22.3/npm 11.19.1,
and pinned Core, fixture and Chromium. Self-test
`b460437cbf894398b41b22f17a1f878b` passed (three browser cases passed and one
deliberate failure). Full run `bd5c6dbe6ec640bb80b2a15cac857987` did not pass.
It verified 44 independent Python cases, four synthetic browser cases, the
Vite build and Core static typing. Ruff formatting and independent Mypy
failed. Core could not initialize because native Windows lacks `fcntl`.
Combined coverage and packaging were not executed. Vite's approximate size
output is not package verification. Real E2E was not run.

**Linux readiness:** owner verified Ubuntu 26.04.1 LTS x86_64 on WSL2,
Git 2.53.0, Python 3.14.4 with fcntl and venv/pip, and native Node.js
24.22.3/npm 11.19.1. At the earlier checkpoint, project checkout and project validations had
not run on Linux. See the later evidence below.
See [Validation tooling](VALIDATION_TOOLING.md) for the next exact action.

## First Ubuntu/WSL2 tooling evidence

Published base `f1f68e40c66a237ec7d1c1bc5be80bae405ab87a`, clean Linux x86_64
checkout on Ubuntu 26.04.1 LTS/WSL2. Git 2.53.0, Python 3.14.4, native Node
24.22.3/npm 11.19.1, Core and fixture 2026.12.0, Chromium revision 1255.
Input fingerprint for all three runs:
`ab46c35b1f0d1373e2f868199621fc543fce549639e6ee701e677a453cc5b708`.

- `e4b3dc3819d24387881301cb80636996`: first self-test stopped at browser
  startup, missing `libnspr4.so`, exit 127; no functional browser case ran.
- After the owner installed Playwright's APT dependencies,
  `a73caaf1683d47b08f955a1d5041015d` passed self-test with three successful
  cases and one expected failure. No Python/npm reinstall or browser
  redownload was needed. This is browser recovery, not interruption recovery.
- `e91c4dc1d3a94ea9af71b65c82bf9b0e` failed overall solely on Ruff B023 and
  independent Mypy typing. The other nine steps passed, including Core,
  combined coverage, build, package and synthetic Chromium. There were
  64 passing functional cases. The package matched the shipped 61,798-byte
  JS with 3,202 bytes of margin. The measured gzip size was 19,826 bytes;
  no cause has been established for the difference from 19,720 historically.
  See [coverage baseline](TESTING.md#first-ubuntuwsl2-coverage-baseline).

This section records historical evidence. See the later Ubuntu/WSL2 runs below.

## Owner validation of d780447

At `d780447e9898068d6857766859b903ecc678be65` the owner used a clean Ubuntu
26.04.1 LTS x86_64 checkout on WSL2, Python 3.14.4, Node.js 24.22.3/npm
11.19.1, and Core and fixture 2026.12.0. The first setup reused Python and
npm and adopted the existing Core environment with all reported requirements
satisfied. The second returned 0 in 7.229 s and reused both virtual
environments and npm. No reinstalls or downloads were observed. This
demonstrates idempotence in that existing environment.

- Self-test `d47652154adb413aaaafe0da7148b7f0` at 20:32:16 UTC on 2026-12-06
  passed in 1.94 s. Three browser cases passed and one expected failure was
  detected. Serialization also passed.
- Full `4df3b8c89e65402099e8fc6bb30139e9` at 20:33:06 UTC on the same date
  failed globally in 18.57 s. 76 cases passed, with no case failures,
  skips, errors or expected failures. Nine of eleven steps passed,
  including both coverage suites, combined coverage, the build, package
  and browser fixtures. Only lint and typing failed. Cache state may have
  affected duration.

Common input fingerprint:
`a734747e34fb49e13bae6a334f6907660d708427c7ba819d98bad7e0a696cc23`.
See [measured coverage](TESTING.md#ubuntuwsl2-coverage-at-d780447).
These results apply to the historical SHA. See the later successful full
run and documentation cold-start evidence below.


## First successful full Ubuntu/WSL2 validation

Owner evidence for clean `a7628dac1dbab796b0cbe2686605b9f25eb6da2e`:
Ubuntu 26.04.1 LTS x86_64 on WSL2, Python 3.14.4, Node.js 24.22.3,
npm 11.19.1, and Home Assistant Core and fixture 2026.12.0.

- `setup-all` returned 0. Both virtual environments, the locked npm
  installation and existing Chromium were reused. Chromium startup was
  verified and the complete-readiness message was printed. No reinstalls
  were observed.
- `self-test` run `8bc8e8c876814dfe9e1824930f88e7de`, 2026-12-06
  20:46:05.807413 UTC, passed in 2.28 s. Serialization and the negative
  control passed, with three browser cases passing and one expected
  failure. There were no unexpected failures.
- `full` run `3bd7df5cb6a44929b775db5d2cb15c20`, 2026-12-06
  20:46:49.351150 UTC, passed in 17.29 s. All 11 steps passed: doctor,
  lint, typing, core-doctor, core-typing, coverage-python, coverage-core,
  coverage-report, build, package and synthetic. All 77 cases passed,
  with zero failures, errors, skips or expected failures.

Both reports share input fingerprint
`a4663ba44e09160dd75c47901c283bc6436544cae5a5d5850a5f98189b43eaa8`.
See [coverage](TESTING.md#ubuntuwsl2-coverage-at-a7628da).
This closes the consolidated automated validation phase for the tested
SHA. It does not establish real laboratory E2E or functional acceptance.

The owner also completed the [documentation cold-start review](VALIDATION.md#repository-only-documentation-cold-start-at-a7628da)
with a minor observation about the initial platform recommendation.

**Lab startup checkpoint.** LAB-001 is closed on the owner's Windows
and Rancher Desktop setup at 602ccff. LAB-002 (demo tracker legacy
warning) and LAB-003 (swap-limit support) were observed again.
See [owner evidence](VALIDATION.md#owner-lab-evidence-at-602ccff).

The consolidated UX candidate passed focused synthetic checks and package
verification. Functional acceptance of the new SHA, Core tests and real
E2E remain pending. See [candidate evidence](VALIDATION.md#consolidated-ux-candidate).


The owner subsequently passed [full on e8619f14](VALIDATION.md#owner-full-run-at-e8619f14).
Real Home Assistant acceptance remains partial. The [native panel alignment
candidate](VALIDATION.md#native-panel-alignment-candidate) has separate
build, package and synthetic Chromium evidence. Owner review, full and
functional acceptance of that candidate remain pending.

## DOC-001 independent review

The v2 external candidate received APTO CON CORRECCIONES. Owner ratification on 2026-12-07 is recorded in [ADR-0014](adr/0014-common-toolbar-and-haui-priority.md). V3 is external and unapproved for application. No new integration evidence.


## Owner validation of df17cee and structural follow-up

Owner-reported on 2026-12-07 for
`df17ceefd2d11c1a9690314a472f6a27bca31524`: official frontend run
`9abf4746d20f43beab3000445fac5085` passed (four browser cases).
Full WSL2 run `5a059af1dfd94221b7473709abe57319` passed (77 cases,
all stages), Python 3.14.4, Core 2026.12.0, Node 24.22.3 and npm 11.19.1.
Inputs SHA-256 `f8918c0286bfb10d456c4082310c9581d53c9e45abf355fc8b6a56753f85ac1f`.
Integration coverage was 866/945 lines and 264/332 branches; scripts
658/962 lines and 232/392 branches. Windows/Rancher Desktop started Core
2026.12.0 on the exact candidate. **Visual acceptance failed** due to
grouped-table geometry and significant native panel differences.
This evidence belongs to df17cee. Later checkpoints require separate owner acceptance.


The structural source was published as review checkpoint `99552c6`.
The H-01/H-02 follow-up was published as `0ea2ab2`. Its owner evidence
and visual rejection are recorded in [Validation](VALIDATION.md#owner-validation-of-0ea2ab2).

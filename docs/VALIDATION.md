# Isolated Home Assistant validation

Use a separate clone at the commit under test and a dedicated Docker Engine or disposable VM. Obtain explicit authorization before running commands, downloading images, starting or stopping containers, or creating test users. Docker Engine and Docker Compose, Git, an available loopback port, and a browser are prerequisites. Confirm the Docker context points at the authorized isolated engine. The procedure assumes a Bash-compatible shell. The Compose file uses Home Assistant Container 2026.12.0 with a dedicated named project volume, a read-only test configuration and integration source, a dedicated non-internal bridge and port 18123 on IPv4 loopback. It does not mount host devices, a Docker socket, or any production directories. The lab is separate from production through its checkout, configuration, project volume and loopback ingress. The bridge permits outbound networking, including access to the Internet or LAN where host policy allows it. Image pulling uses the Docker host's network. Budget 5 GB of disk and 2 GB of RAM for Home Assistant, plus browser and host overhead. Compose caps the container at 2 CPUs and 2 GB. These estimates are not measurements.

From the isolated clone root, after authorization:

```sh
git status --short --branch
git rev-parse HEAD
docker context show
docker version
docker compose version
docker compose -f environments/testing/compose.yaml config
docker compose -f environments/testing/compose.yaml pull
docker image inspect ghcr.io/home-assistant/home-assistant:2026.12.0 --format '{{.Os}}/{{.Architecture}} {{json .RepoDigests}}'
docker compose -f environments/testing/compose.yaml up -d --pull never
docker compose -f environments/testing/compose.yaml ps
docker compose -f environments/testing/compose.yaml logs --tail=100 homeassistant
```

Check the rendered bindings and volume names before running pull or up. The service should be reachable at http://127.0.0.1:18123/ from that host. Remote browsers may need an authorized local tunnel. Keep the port local. Create fresh test credentials through onboarding and avoid any cloud account or production credential. In Settings, add Device Battery Manager and open the Batteries panel. Demo supplies independent registered devices with percentage readings. The test helpers and template entities provide controlled orphan percentage and binary readings. Test device-attached association editing with the Demo devices; use the in-memory regression for the mixed same-device and restricted-entity cases until equivalent isolated fixture data is available. Stock non-admin users can read entities by default, so an ordinary non-admin account only establishes write denial and does not prove a restricted entity policy. Use separate approved fixture evidence for read restrictions if the test UI cannot express them.

| Area | Evidence to collect |
| --- | --- |
| Setup and discovery | Install, open the route, check Demo device readings, change the test percentage through 0, 5, 20, and 60, toggle the binary source, and exercise the unknown and online switches. Record the reported state and the set's completeness. |
| Configuration and lifecycle | Rename and remove a test source, move a Demo device to a different area, assign a tracked source, restart and verify persistence, unload and reload, check panel removal and return. |
| Security and live updates | Compare administrator and non-admin access, verify restricted reads against a known test policy, change only a hidden source, and confirm the visible counts and updates are unchanged. Disconnect and reconnect with the panel open. Inspect WebSocket subscribe and unsubscribe frames for duplicates and verify controls recover. |
| Multiple pages | Use a test inventory exceeding 100 rows for the browser case, or record the authenticated Core fixture with a limit of 2 as separate partial evidence. Compare both sort directions, match a later-page name, check low-only and total, and confirm changing criteria resets the page. |
| Visual and accessibility | Capture cards, table, filters and details at desktop and mobile widths in both themes. Check keyboard focus, Escape and focus return, screen-reader names and live status, contrast, zoom and reflow at 320 CSS px, English and Spanish, and RTL with a supported user locale. Check the shared title after a different system language and integration reload. |
| Resources | Record idle and update CPU/RAM samples, architecture, digest, commit, OS and browser, results, unexpected behavior and sanitized logs. |

For runtime evidence and cleanup, run from the same directory only with the relevant authorization:

```sh
docker compose -f environments/testing/compose.yaml exec -T homeassistant python -m homeassistant --version
docker compose -f environments/testing/compose.yaml exec -T homeassistant python --version
docker compose -f environments/testing/compose.yaml restart homeassistant
docker compose -f environments/testing/compose.yaml stats --no-stream homeassistant
docker compose -f environments/testing/compose.yaml logs --tail=100 homeassistant
docker compose -f environments/testing/compose.yaml down
```

`down` retains `battery-manager-test_ha_test_config` with demo accounts and local assignments. Reuse it for recovery by starting the same project again. Delete only the named test volume under separate destructive authorization. The image remains in the engine cache and may be shared. Return the command results and sanitized visual evidence without credentials, tokens or unrelated records.

## Laboratory startup findings

- **LAB-001 — Loopback port unpublished.** On clean
  `176064d7cc831c825df70233986b3cabc4c0a3fe`, the owner used Windows,
  Rancher Desktop, Docker context `default` and Compose v5.7.0. The local
  Home Assistant Container 2026.12.0 image was Linux amd64, digest
  `sha256:c9919da0a62f34530d1c640e15c4ec145e86360e22c30d6c55fb59304824f6b6`.
  Rendered Compose configuration had the correct mounts, volume, limits
  and `127.0.0.1:18123` binding. `up -d --pull never` created the lab and
  Core detected the custom integration, but `ps` showed only `8123/tcp`,
  inspect reported `{"8123/tcp":null}`, and `Test-NetConnection` failed.
  The internal-only network prevented publication in this environment.
  The owner approved a dedicated non-internal bridge with outbound access.
  Resolved in the owner's documented environment at 602ccff.
  [Moby discussion](https://github.com/moby/moby/discussions/53256)
- **LAB-002 — Demo tracker warning.** Core warned that the legacy
  `demo.device_tracker` platform will be removed in 2027.5. Track for a
  later review of the lab fixtures. Demo entities are unchanged.
- **LAB-003 — Swap-limit warning.** The host kernel reported missing
  swap-limit support. Informational for this lab run. No host changes
  were made or are needed for LAB-001.

### Recreate only the existing lab project

Use the corrected SHA in the independent checkout, with the same Docker
context, Compose project and lab port as before. Stop if the project or
named volume differs from the original lab. In PowerShell, from the lab
checkout root:

```powershell
docker context show
docker compose -f environments/testing/compose.yaml config
docker volume inspect battery-manager-test_ha_test_config
docker image inspect ghcr.io/home-assistant/home-assistant:2026.12.0 --format '{{.Os}}/{{.Architecture}} {{json .RepoDigests}}'
docker compose -f environments/testing/compose.yaml down
docker compose -f environments/testing/compose.yaml up -d --pull never
docker compose -f environments/testing/compose.yaml ps
$id = docker compose -f environments/testing/compose.yaml ps -q homeassistant
docker inspect $id --format '{{json .NetworkSettings.Ports}}'
Test-NetConnection 127.0.0.1 -Port 18123
```

Check each command before continuing. `down` without `-v` or `--rmi`
removes the lab container and its project network while preserving the
named volume and cached image. `--pull never` reuses that image. No
prune or explicit volume removal is needed. With a custom `HA_TEST_PORT`,
check the rendered port and use it in the connection test. Confirmation
requires a loopback-only host binding in inspect, a successful TCP check,
the Home Assistant page opening at that port, and the existing lab
configuration still present. Then resume owner-led acceptance.

## Automated evidence and known Core warnings

GitHub Actions already exercises authenticated WebSocket requests, registry changes, reload, assignment persistence, and pagination/security using Core 2026.12.0 in memory. CI also rebuilds and checks the shipped panel. It is not a recorded browser or Docker session.

In [run 47581989353](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47581989353), six `NotAppKeyWarning` occurrences are emitted by Core's compatibility application assignment in [HTTP server](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/server.py#L393). The authenticated test adds one from the supervisor socket flag in [HTTP constants](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/const.py#L94) and one from authenticated request state in [HTTP auth](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/components/http/auth.py#L250). These locations are Core code reached via the official fixtures and HTTP middleware. No integration site produced any of the eight warnings. Leave them visible and recheck when updating Core.

## First-panel review with a mixed source

If the isolated test instance already has a test MQTT broker, use [MQTT discovery](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery) with the public `mqtt.publish` action. Publish the two retained discovery messages below and give the resulting device an area in Settings. Each row gives the topic and JSON payload. Both use the same test device identifier. No changes are needed in the integration checkout.

| Topic | Payload |
| --- | --- |
| `homeassistant/sensor/dbm_review_level/config` | `{"name":"Battery level","unique_id":"dbm_review_level","state_topic":"dbm/review/level","device_class":"battery","unit_of_measurement":"%","device":{"identifiers":["dbm_review"],"name":"DBM mixed review"},"availability_topic":"dbm/review/level_available"}` |
| `homeassistant/binary_sensor/dbm_review_low/config` | `{"name":"Battery low","unique_id":"dbm_review_low","state_topic":"dbm/review/low","device_class":"battery","device":{"identifiers":["dbm_review"],"name":"DBM mixed review"},"availability_topic":"dbm/review/low_available"}` |

Publish `online` to both availability topics, `90` to `dbm/review/level` and `OFF` to `dbm/review/low`. Expect one set at 90% and normal status. Change the binary topic to `ON`. The shape and number should remain at 90% and the status should become low. With the binary signal off, verify 12% low and 4% critical. At 0% and binary on, verify an empty charge icon and critical status. At 80% with the binary availability topic offline, expect normal and partial data. Set the percentage to `unknown`, return the binary availability online and publish `ON` for low with partial data and no percentage. Open the source details to compare individual readings. Clean up the discovery entries by publishing empty retained payloads to their configuration topics. Without an existing broker, use the automated mixed-source evidence and the existing orphan helpers for separate browser checks. Treat the combined browser check as pending.

On cards and table, compare the overall attention indicators to the list result count while applying filters. Use an orphan source at 0% to see pending attention separately. In filters, search for an area, select it, clear the search and use Apply. Verify Reset changes the draft and Cancel, Escape or the top close button discard it. With mobile width and zoom, scroll the filter body with both action rows visible. Repeat on details and presentation, including the administrator's edit form.

## Independent documentation audit — 2026-12-06

Owner supplied an independent cold-context review of [98a9c7d](https://github.com/jpg-homeassistant/ha-battery-manager/commit/98a9c7ddd291b002a70379ba1b495caea29eab45). The reviewer reported static inspection of documentation, code, tests, workflows and effective Rulesets, and successful existing [CI 47664733247](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47664733247) (seven jobs). No new tests or real HA validation were performed. Conclusion: continuity favorable with conditions; a new agent reconstructed scope, architecture, authorization boundaries and next work. This is not a security certification or merge approval.

The focused follow-up on 2026-12-06 reviewed [738abd4](https://github.com/jpg-homeassistant/ha-battery-manager/commit/738abd4576beef06fb2f1d1fef1af2869bdd9a2e) and concluded **documentarily suitable (APTO DOCUMENTALMENTE)** with no documentary blockers. The comparison contains twelve Markdown files and no code, tests, dependencies, workflows or bundle changes. [CI 47665712982](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47665712982) had seven successful jobs.

| Finding | Disposition |
| --- | --- |
| H-03, H-05 | Resolved |
| H-04 | Resolved in the documentation |
| H-06 | Partially resolved, with no remaining blocker |
| H-07 | Clarified; manual owner approval remains an operational limitation |
| H-10 | Resolved for the current scope |
| H-01, H-02, H-08, H-09 | Non-documentary work remains open |

N-01 is a minor wording observation about separating observed architecture from required contracts. Final transfer and inspection of a tree without `.agent/` remain pending. Remove those files only after authorized transfer and before an eligible merge.

## Stabilization and experimental validation

**Static review.** Core fixture evidence covers setup, unload/reload, panel removal, registry changes, permission-filtered queries, shared persistence and subscription cleanup. The manager listens to registry changes and scoped state events, coalesces updates, cancels callbacks on close and disables writes while unloading. WebSocket projections apply entity permissions before grouping, aggregation and pagination; shared writes use validated IDs, administration and read checks, serialized Stores, and no writes to original entities. These are exercised paths and design mitigations, not soak evidence. State changes can still recompute an entire authorized snapshot per subscriber. High event rates, reconnect and restart behavior, memory growth and write-error recovery on actual storage remain measurement targets. The reproduced selector defect is frontend-only. The availability facet uses authorized row categories and displays only options present in the inventory.

**A — Lab.** Reuse the isolated Rancher Desktop project and volume. Record exact Core and integration SHA. Try every grouping across repeated Cards/Table switches and reload; check switch and checkbox behavior, row activation and focus restoration by keyboard and touch, availability options, counts and percentage fields. Exercise administrative and regular accounts, assignments, renamed and unavailable sources, WebSocket disconnect/reconnect, integration reload and one restart. Review light and dark themes, mobile and logs. Record CPU and memory alongside a comparable workload.

**B — Observation.** Over several days, use the panel normally and record timestamped errors, update lag, missed readings, reconnections, preferences and assignments, and whether resource use drifts. Compare with equivalent baseline activity without the integration where feasible. Use the same sampling approach and record changes in workload and restarts. Investigate sustained deviations instead of using unmeasured limits.

**C — Production decision.** This is preparation only. Before requesting approval, identify exact production Core and candidate SHA, obtain compatibility evidence for the pair, complete lab observation, and prepare a verified backup and restore plan. If authorized later, pin the installed code to the candidate SHA, observe startup and normal activity, and retain the prior package or removal procedure. Stop on lost data, repeated integration errors, unstable Home Assistant behavior, or unexplained resource growth. Disable or remove through the supported lifecycle and restore the known-good state or backup as necessary. Revalidate each Core update before depending on an experimental installation. Do not update production merely to install the integration. No production changes or access are authorized here.

The dependency-free browser regression at `frontend/tests/grouping.html` can be loaded from a repository-root static server. It exercises the distributed bundle and a synthetic WebSocket, including repeated view switches and saved preference restoration. It does not execute Home Assistant.

## Offline catalog lab check

Use the approved isolated environment. Check one exact device match and one device with no match. Review type and quantity in the detail modal, then activate the single optional card field and verify that roster and table behavior are unchanged. Select Custom for the joint type/quantity pair, prefill known values, require both valid values before saving, restart, and restore both to Automatic. Verify legacy partial records remain unchanged until explicitly replaced. Test orphan metadata by stable registry identity, rename and reassociation (separate inactive overrides), duplicate shared aliases across pages/areas, original-name search, clearing aliases, partial-save failure and retry. Check user-specific EN/ES, fallback and native state formatting, UX-001 alignment and single activation, keyboard/touch, and read/write permissions. Check a device with multiple physical sets, a read-only account, and a failed save that leaves the draft available. During observation record logs, CPU and memory against the previous panel build under comparable activity. A short executor measurement is not a real-HA resource baseline.

## P0 continuity audit of 4b4d405 — 2026-12-06

Owner supplied a separate cold-context audit of 4b4d40587fcf23d6bb7499bd4be2b040c9c162ce. CI 47677764379 passed seven jobs; push foundation-gate is not PR quality-gate. Reviewer inspected visible Rulesets, not the inaccessible aggregate effective-rules endpoint. Chromium fixtures exist but are not executed by CI. Verdict favorable with conditions (0 critical, 4 high, 5 medium, 2 low). Initial repo+branch recovery succeeded; four lifecycle scenarios were assessed statically, not independently executed.

| Audit-specific ID | Finding and corrective disposition |
| --- | --- |
| H-01 | Execution restrictions at risk: consolidated in Development |
| H-02 | Approval provenance: clarify retrospective ADR evidence and limits |
| H-03 | Interrupted operation recovery: mandatory HANDOVER fields in AGENTS |
| H-04 | Temporary knowledge loss: transfer inventory in Development; actual final-tree review pending |
| H-05 | Obsolete lab steps: joint mode and current cases above |
| H-06 | Browser evidence reproducibility: procedure in Testing; missing historical metadata remains unknown |
| H-07 | Compose description: corrected in Testing |
| H-08 | Quality scale deliverable: explicitly pending in Status/Traceability |
| H-09 | Historical audit IDs: clarify below |
| H-10 | Historical progress ambiguity: warning/index |
| H-11 | Bootstrap ambiguity: historical-only warning |

Earlier audit of 98a9c7d used a different ID namespace: H-01 real lab, H-02 frontend budget, H-03 architecture current/future distinction, H-04 persistence boundaries, H-05 policy proposed/effective distinction, H-06 approval provenance, H-07 manual owner gate, H-08 compatibility, H-09 accessibility/localization, H-10 traceability. The focused 738abd4 follow-up dispositions are in the earlier table; these short descriptions are reconstructed from available project records, not verbatim original findings. Do not conflate them with the 4b4d405 audit.

Independent follow-up must verify each correction, repeat cold repo+branch recovery, and distinguish documented readiness from actual interrupted-work recovery, hotfix execution and final tree without .agent. No new execution evidence is claimed by this documentation change.

P0 documentary continuity and context-free repository recovery are closed per owner review at the a21f68a checkpoint. Actual interruption recovery and final continuity transfer remain pending. The tooling candidate has not been run by the agent. Follow [Validation tooling](VALIDATION_TOOLING.md) for controlled validation.

## Repository-only documentation cold start at a7628da

The owner began a fresh conversation outside the project context and
provided only the repository URL, branch and goal of preparing Windows
for development and all tests using the repository documentation.
The agent correctly found the project, branch and a7628da SHA, required
versions, the native Windows fcntl limitation, WSL2 for full suites,
platform separation, official scripts, Chromium host dependencies,
report interpretation and negative control, lab boundaries, and safety
and authorization constraints. It distinguished historical evidence
from validation of the candidate that had not yet been recorded.

The review passed with a minor observation. The first recommendation
included native Windows and WSL2 setups. When asked to minimize duplicate
installations, the agent recommended WSL2 as the single complete
development environment, Windows as host, separate Python virtual
environments inside Linux, checking existing tools first, and deferring
container tooling until real laboratory work. The guide now leads with
that path. The exercise did not execute a fresh installation or recover
an interrupted run. It does not establish lab E2E or product acceptance.


## Owner lab evidence at 602ccff

On Windows with Rancher Desktop, Docker context `default` and Compose
v5.7.0, the owner used the clean detached checkpoint
`602ccff649e81198f20093524147f54e617e215b` and the cached Linux amd64
Core 2026.12.0 image recorded above. The owner recreated the lab container
and network, retained the named volume and used `--pull never`.
Inspect returned `{"8123/tcp":[{"HostIp":"127.0.0.1","HostPort":"18123"}]}`
and `Test-NetConnection` returned `TcpTestSucceeded : True`. The owner
completed onboarding, installed the integration and opened the panel
from the sidebar. This closes LAB-001 for that setup. Onboarding took
place after recreation, so persistence of an earlier customized
configuration remains unverified. Outbound access follows host policy.

LAB-002 and LAB-003 recurred and remain future follow-up and informational,
respectively. Core also emitted its standard custom-integration warning.

The owner saw four results in Spanish: Battery test level at 0% critical,
Battery test low signal normal without a percentage, Carbon dioxide at
99% normal and Outside Temperature at 12% low. Table view identified
unassigned readings. The owner added Battery Charging, confirmed it
was removed from the selector and saw the native state “No está cargando”.
The new “Estado de carga” and “Temperatura” labels persisted on reopening.
The original device name remained available in details and configuration.
Searches for `Tempe`, `Temperature` and `Temperatura` showed correct
counts. Zero results and clearing back to four cards worked. Table and
cards switched both ways. Level grouping showed two results in 0–20%,
one above 80% and one without a percentage. Dialog headers and footers
remained fixed during scrolling.

## Consolidated UX candidate

Focused validation used existing tools. Strict TypeScript checking, Vite
production build, focused Ruff checks and the panel translation unit
check passed. Synthetic Chromium passed grouping, preference switches,
localization and the expanded lab-corrections fixture (30 assertions).
The last fixture covers save and partial failure, local label edits,
focus, inheritance, duplicate prevention, search width and logical-end
counts in LTR and RTL. It uses a simulated Home Assistant connection.

The existing package-verification function ran in isolation because the
host Python cannot run the full developer CLI. It checked the archive,
required catalog, locale and license files and byte equality of the
built and shipped JavaScript and notices. The bundle went from 61,798 B
to 64,329 B (+2,531 B), and from 19,826 B to 20,494 B gzip (+668 B).
Raw headroom against 65,000 B is 671 B.

The Normal count now comes from the same authorized inventory aggregation
as other states, before pagination. A Core regression covers permissions
and totals across pages and awaits execution in the owner's environment.
Search and filter semantics and alert thresholds remain unchanged.

On the exact reviewed SHA, confirm the new layout, editing, search and
counts in the isolated lab, including the unfiltered expectation of
Critical 1, Low 1 and Normal 2. Live updates, all availability states,
filter combinations and cancellation, ranges and sorting, all groupings,
multiple information rows and field inheritance combinations, restarts,
assignments and permissions, mobile, themes, full accessibility, prolonged
stability and real E2E remain open. Continuity transfer, coverage,
compatibility, translations and safe unattended automation remain tracked.


## Owner full run at e8619f14

The owner reported a passing clean-checkout run
`1dc0d54cda554492a54692da83ad20fc` on
`e8619f14f2a2b298d6db0e0efa4fc39476991056` at
`2026-12-06T23:24:55.879004+00:00`. Duration was 53.52 seconds.
All 11 steps passed, with 77 tests passed and zero failures, skips or
errors. Environment was Ubuntu/WSL2, Python 3.14.4, Node 24.22.3,
npm 11.19.1, Home Assistant Core and fixtures 2026.12.0. Fingerprint
`e36729d67b8bfdd124a538f0c53931f88425aeeedb9e718cb3fe479622cf3369`.
Integration coverage was 866/945 lines and 264/332 branches. Scripts
coverage was 658/962 lines and 232/392 branches. ConfigFlow coverage
was 11/11 lines and 2/2 branches. Real-HA acceptance remains partial.

## Native panel alignment candidate

Strict TypeScript and the pinned Vite production build passed. The
panel translation check passed. All four existing fixtures passed in
synthetic Chromium at 360 px (75 grouping, 30 lab corrections, 7
localization and 51 preference-switch assertions). The 75 grouping
assertions also passed at 1,100 px. This exercised the view popover,
shared query grouping, disclosure, filter and search continuity,
sort, sticky header, dialog body scroll, cancel focus return and
LTR/RTL filter positioning. Permission projection and backend queries
are unchanged. Earlier Core evidence belongs to the base SHA.

The existing package check ran in isolation from the developer CLI
and checked ZIP contents, resource parity and the unchanged size gate.
The distributed JS is 64,972 B (+643 B), 20,600 B gzip (+106 B) with
28 B of raw headroom. The pinned build reported its own gzip estimate
at 20.90 kB. CI, full, coverage, Docker, real HA and real E2E were not
run for this candidate.

After separate publication approval, use the exact candidate in the
existing isolated lab, retaining the image and volume. Run the existing
`full` validation in the owner's validation checkout. Check both views
with search and filters applied, grouping and scrolling across pages,
sort direction per view, Apply/Cancel/Reset, and the unfiltered reference
counts Critical 1, Low 1, Normal 2. Compare the layout in light and dark
themes, desktop and mobile, keyboard and assistive technology. Confirm
original names, local label edits, partial saves and preference
inheritance. Compare behavior with [the pinned frontend references](ARCHITECTURE.md).

## Owner validation of 0ea2ab2

Owner-reported on 2026-12-07 for clean
`0ea2ab292893fc35aeb220719e77d58b849f5ba2`.
Input SHA-256 `c7bf5c2c9aceb6e760ed0b80edf7308b9d235679686ad64eeb7851922969569c`.
Ubuntu/WSL2, Python 3.14.4, Core and fixture 2026.12.0, Node 24.22.3
and npm 11.19.1. Packaged bundle 64,964 B raw, 21,000 B gzip,
36 B below the 65,000 B cap. Bundle SHA-256
`f4f26cd47cf98808ea6c9c2961da0ab727bbceec812ae804bedcedaefa8eb8a2`.

| Official local run | Duration | Owner-reported result |
| --- | ---: | --- |
| `6ae3d388c5fe4a2ca15ce12731d0ecd8` | 6.25 s | Frontend build, package and synthetic checks passed. Four cases passed, with zero failures, errors or skips. |
| `5755c54eb1804492b43b97054ae0e285` | 18.9 s | All 77 cases and 11 stages passed, with zero failures, errors, skips or expected failures. |

Independent static review found H-01 and H-02 corrected with observations.
This is official local validation evidence. Matching GitHub CI evidence
and complete functional acceptance remain unestablished.

### Owner visual rejection

The owner updated the existing isolated Windows/Rancher Desktop laboratory
to this SHA and explicitly rejected visual acceptance in real Home
Assistant. The following are observations on this checkpoint.

- The header sits slightly out of vertical alignment with the native
  sidebar separator. The title is too bold, and text-bearing toolbar
  buttons are elliptical.
- The overflow menu lacks expected native iconography and selection
  treatment. Grouping and sorting dropdowns are too wide, have separately
  bordered items and use non-native selected styling. Their triggers do
  not show selected criteria. Grouping actions lack separation.
- Search does not incorporate the authorized result count as Devices does.
  Inventory keeps lateral margins and uses different row typography.
  Grouped-table geometry improved substantially, but visual parity was
  insufficient.
- Desktop filters differ in category layout, expansion, icons, checkbox
  placement, spacing and clear actions. Percentage range inputs overflow
  their allotted space and the pane has an unwanted horizontal scrollbar.

Static explanations to verify in the relevant block include circular
`button.icon` styling on text controls, shared generic styling across
buttons, inputs, selects and cards, menu inheritance from generic button
and dialog surfaces, a title size token without native normal weight,
and minimum header height without exact outer geometry. These are
investigation leads. No fixes are recorded for these observations.

H-03 remains pending: open Filters on either side of 760 px, resize
across the boundary while open, then close and reopen. Check geometry,
modality, focus and retained selection in both directions. Also verify
mobile query failure feedback and coexistence of nonmodal filters with
other dialogs. Preserve earlier functionality, permissions, theme,
keyboard, locale and persistence checks. See the [component investigation
sequence](ROADMAP.md#ha-ui-work-sequence).

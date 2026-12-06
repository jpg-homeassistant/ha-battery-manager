# Portable validation commands and evidence

Run from the repository root with Git, Python 3.14.2+ in the 3.14 series
(the CI pin is in `.python-version`) and, for frontend checks, Node.js
24.22.3. The programmer runs these commands. Agents inspect and edit code
but require explicit permission to install or execute validation tools.
Setup creates isolated repo-local environments and downloads the frozen
requirements. Normal validation never installs dependencies.

| Setup | Effect |
| --- | --- |
| `python scripts/dev.py setup` | Installs development tools into `.venv` |
| `python scripts/dev.py setup-core` | Installs pinned Core, its fixture dependencies and tools into `.venv-ha` |
| `npm --prefix frontend ci --no-audit --no-fund` | Installs locked frontend tools including Playwright |
| From `frontend/`, `npx --no-install playwright install chromium` | Downloads the Playwright-pinned Chromium build; the host needs its standard browser libraries |

The browser tooling is development-only. Playwright and playwright-core
1.65.2 are Apache-2.0. Playwright Core owns the Chromium revision and
distribution. The browser and its notices stay in the local Playwright
cache. No browser dependency ships with the integration. No synthetic test
requires an actual Home Assistant installation, container or login.

Commands below use the prefix `python scripts/dev.py`.

| Command | Scope |
| --- | --- |
| `doctor`, `lint`, `typing`, `test` | Dependencies, non-mutating style, strict typing and independent Python tests |
| `check`, `ci` | All four independent checks |
| `format` | Explicitly formats the local source tree; review the resulting diff |
| `core`, `core-ci` | Core fixtures; `core-ci` adds dependency and adapter typing checks |
| `coverage` | Independent and Core tests with line/branch instrumentation, then combined JSON |
| `build`, `package` | Typecheck and build, or compare the built and shipped bundle and verify the tracked ZIP |
| `synthetic` | Four existing HTML regressions, loopback and Chromium, against shipped JS |
| `frontend-ci` | Build, package and synthetic Chromium |
| `full` | All ordinary candidate checks, with each Python suite running once with coverage |
| `e2e` | Separately authorized real-lab, read-only browser check |

To validate failure propagation, set `DBM_SYNTHETIC_NEGATIVE_CONTROL=1`
in the shell and run `python scripts/dev.py synthetic`. On PowerShell,
use `$env:DBM_SYNTHETIC_NEGATIVE_CONTROL = '1'`; on POSIX use
`DBM_SYNTHETIC_NEGATIVE_CONTROL=1 python scripts/dev.py synthetic`.
Expect one failed fixture and a nonzero exit; unset the variable before
the normal run. The server modifies only the served assertion for that
run. It does not modify the source. Never count the canary as passing
validation. Use `frontend-ci` or `full` to establish that synthetic
checks use a bundle that matches the candidate source. The gate requires
one successful case for each fixture in the manifest, with its exact
assertion count. Empty, duplicate, skipped, failed or partial evidence
cannot pass.

## Evidence contract

Each invocation creates `test-results/<run-id>/` and prints the path to
`summary.md`. A separate directory prevents runs overwriting one another.
Share the compact summary first, then `errors.md` or
`coverage-summary.json` only if needed. Read targeted module/line entries
from `coverage.json` only for diagnosis. Inspect native JUnit, synthetic
screenshots or other diagnostics last. Do not copy entire report directories
or console output into agent context. Review any diagnostic for sensitive
content before sharing. E2E records contain a generic failure only, with no
screenshots, traces, URLs, credentials or browser state. CI appends a short
summary and does not upload test-result directories or screenshots.

`results.json` records scope, step exit codes, test counts, time, host Python
and candidate identity. `quality-summary.md` records check status.
Suite subdirectories contain native JUnit. The frontend subdirectory
also contains the verified package and size metadata when applicable.
The manifest starts incomplete and can pass only after successful required
checks and an unchanged identity. A failed, partial, missing, skipped or
stale required result cannot pass a gate. Diagnostic output may survive a
failed run. Match SHA and fingerprint before citing evidence from multiple
suites. Keep real-lab evidence separate from Core and synthetic checks.

The fingerprint covers the current on-disk bytes at tracked paths in
`scripts/`, `tests/`, `ha_tests/`, `custom_components/`, `frontend/`,
`requirements/`, `environments/testing/` and `.github/`, plus root
`.gitattributes`, `.gitignore`, `pyproject.toml`, `.python-version` and
`LICENSE`. This includes the package lockfile, fixture manifest, Core
requirements, workflows, lab configuration, and distributed assets.
Staged and unstaged edits affect the hash through their working-copy bytes.
A missing tracked path changes the fingerprint; a symbolic link contributes
its link target string. Untracked inputs count only in these paths, with
extensions .py, .ts, .js, .mjs, .json, .yaml, .yml, .html, .txt or .toml,
and only when Git does not ignore them and the local/private-name filter
allows them. The browser negative control also gets its own fingerprint.

This is validation-input identity. The separate Git dirty flag describes
the wider worktree. Root documentation, private lab data and authentication,
ignored output, installed dependencies and machine settings fall outside
the input hash. Never track a credential. The hash is rechecked at run
completion. A paused or interrupted process does not publish success.
An older success applies only to its own candidate. Do not use a previous
report to fill a missing check.

Coverage combines executed line/branch datasets for the same run using
coverage.py. Reports distinguish scripts, integration, and ConfigFlow
plus integration module gaps. Coverage does not establish requirements
coverage or behavior on hardware. Browser source coverage is pending
separate instrumentation. No new coverage threshold is enforced until
the baseline and adoption decision are reviewed.

## Isolated real Home Assistant

Use the existing disposable test environment in `environments/testing`
with its deterministic `sensor.battery_test_level` fixture and a dedicated
local test account. The test expects an untouched orphan, automatic mode,
and a known UI layout. Do not point the command at production. The check fills a draft in the panel, clicks the localized Cancel button,
reopens settings and verifies Automatic mode. It intercepts and rejects
persistent panel writes. It does not start containers or restart
Home Assistant.

In the isolated lab only, choose a unique random 32-character lowercase
hex marker. Put a file named `dbm-lab-<marker>.txt` under that instance's
`/config/www/` containing the line `DBM disposable lab <marker>`. Confirm
the existing lab port maps to the isolated config in Compose and that the
file is served under `/local/`. The E2E checks this marker before loading
the browser authentication state. The marker is an identity check, not an
authentication secret. Do not add it to any other instance.

Create `environments/testing/.auth/lab.json` with `url` (the exact loopback
origin with explicit port, e.g. `http://127.0.0.1:18123/`) and `marker`.
From `frontend/`, run
`npx --no-install playwright codegen --save-storage=../environments/testing/.auth/ha.storage-state.json http://127.0.0.1:18123/`,
log in directly to your lab and close the capture. Use the same origin
in both commands. Files in `.auth` stay local and ignored. Keep them out of
uploads and remove them when finished. If marker or authentication fails,
check the selected lab and stop. The temporary draft is deliberately changed and then discarded. Persistence across save/restart and
real permission, accessibility, theme, locale and performance checks remain
separate owner validation.

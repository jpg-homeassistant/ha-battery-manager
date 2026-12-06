# Portable validation commands and evidence

## Preparation on a fresh machine

Use Git, the Python 3.14.10 CI pin from `.python-version` (the current
setup guard allows Python 3.14.2+ in the same series), and Node.js 24.22.3
with npm. The setup guard is a tooling setting, not a verified minimum for
every Core release. Windows native preparation was observed with Git
2.56.1, Python 3.14.10, Node.js 24.22.3, npm 11.19.1, Core and
pytest-homeassistant 2026.12.0, and Playwright Chromium v1255.
Linux and macOS instructions are intended for native use; this candidate
has no fresh human preparation or full validation evidence there.

- Windows: WinGet can install Git (`winget install --id Git.Git --exact`).
  Use `winget show --id Python.Python.3.14 --exact --versions` and
  `winget show --id OpenJS.NodeJS --exact --versions` to check availability
  before selecting the exact pins via `winget install --id <id> --exact --version <pin>`.
  For unavailable pins use the official [Git](https://git-scm.com/download/win),
  [Python 3.14.10](https://www.python.org/downloads/release/python-31410/)
  and [Node.js 24.22.3](https://nodejs.org/dist/v24.22.3/) installers.
  Reopen PowerShell and check `git --version`, `py -3.14 --version`,
  `node --version`, and `npm.cmd --version`. WSL and Docker are unnecessary.
- Linux and macOS: provision the exact Python and Node versions using the
  official distributions or a version manager and use the native terminal.
  Check `git --version`, `python3.14 --version`, `node --version`, and
  `npm --version`. Chromium needs the platform libraries documented
  by [Playwright](https://playwright.dev/docs/browsers).
  If Linux lacks host libraries, a programmer may provision them separately
  with `npx --no-install playwright install-deps chromium` from `frontend/`.
  This can require administrator privileges and is outside setup-all.

Clone into a new directory outside any existing checkout or lab mount:
`git clone --branch feature/initial-integration --single-branch https://github.com/jpg-homeassistant/ha-battery-manager.git dbm-validation`.
Enter that directory, run `git switch --detach <reviewed-full-SHA>`,
verify `git rev-parse HEAD` against the requested SHA, and check
`git status --porcelain` before proceeding.

Run `py -3.14 scripts/dev.py setup-all` on Windows or
`python3.14 scripts/dev.py setup-all` on Linux/macOS. It runs Python setup
for `.venv` and `.venv-ha`, locked npm installation, then Playwright's
Chromium installation, stopping on failure. Setup is explicit and is run
by the programmer. Normal validation never installs dependencies.
On Windows the runner uses `npm.cmd` and `npx.cmd`; use those names for
manual invocations if PowerShell blocks the .ps1 shims.

If setup is interrupted, keep the same checkout and environments. Check
the exact SHA and tool versions again. Resume only the failed stage:
`scripts/dev.py setup`, `scripts/dev.py setup-core`,
`npm ci --no-audit --no-fund` inside `frontend/`, or
`npx --no-install playwright install chromium` inside `frontend/`.
Use the correct Python launcher and Windows .cmd shims for these commands.
After updating within the same checkout, reuse environments if Python,
Node, requirements and the lockfile are unchanged. Keep cached Chromium.
An interrupted test run is incomplete; start a new run for the missing
scope. Preserve prior reports and compare fingerprints before combining
evidence.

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

Run `scripts/dev.py self-test` once for the candidate, using the Python
launcher above. It checks serialization and runs the four fixtures with a
deliberate final assertion failure in grouping. Success requires browser
exit 1, valid JUnit, all four expected counts, the exact grouping error
`DBM_EXPECTED_NEGATIVE_ASSERTION`, and three passing peers. No environment
variables or edits are required. Follow with `scripts/dev.py full` for the
ordinary suite. The self-test's expected failure is separate evidence.
Use `frontend-ci` or `full` to pair synthetic checks with a verified build.

## Evidence contract

Each invocation creates `test-results/<run-id>/` and prints the path to
`summary.md` relative to the repository, using forward slashes. Reports remain UTF-8.
If the optional CI summary copy fails, its warning does not change the result
of the completed validation. A separate directory prevents runs overwriting one another.
In PowerShell read reports with `Get-Content -Raw -Encoding UTF8 <path>`.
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
allows them. The self-test records its own run and scope.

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

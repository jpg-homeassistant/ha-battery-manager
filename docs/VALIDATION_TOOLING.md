# Portable validation commands and evidence

## Choose a platform

**On Windows, Ubuntu on WSL2 is sufficient and preferred when you want one
environment for all automated suites.** Use Windows as the host and reuse
working Linux Git, Python, Node.js and dependencies before installing
anything. Native Windows setup is optional for partial or complementary
checks. There is no need to duplicate the Linux tools in Windows or install
a container engine for this workflow.

Keep day-to-day development, the independent checkout used to record
validation evidence, and the isolated real Home Assistant laboratory
separate. In the Linux validation checkout, keep `.venv` and `.venv-ha`
separate while reusing compatible installations across candidates.
Reserve laboratory infrastructure for separately authorized real tests.

| Platform | Recommended scope | Evidence |
| --- | --- | --- |
| Native Linux | All checks, including Core fixtures and combined coverage | Reference platform; owner completed full validation on Ubuntu/WSL2 |
| Ubuntu on WSL2 | Same Linux workflow in an independent Linux checkout | Owner verified setup reuse, self-test and full at a7628da; see [STATUS](STATUS.md#first-successful-full-ubuntuwsl2-validation) |
| Native Windows | Independent Python, frontend, packaging and browser checks | Owner verified 44 independent cases, Vite build, four browser fixtures and the self-test on the prior SHA; packaging did not run |
| macOS | Independent Python and frontend commands; Core is exploratory | Prior CI covered independent Python; complete native Core validation is unverified |

Core's test startup imports the runner and needs `fcntl`, which native
Windows lacks. Successful installation of Core packages or the presence of
`fcntl` on another OS does not establish a working Core test environment.
Use native Linux or WSL2 for full acceptance. The script never starts WSL.
Git, Python, Node and Chromium are development tools. WSL, Docker, Rancher
Desktop and a real Home Assistant instance are unnecessary for independent
checks. The Core suite uses in-memory fixtures. E2E is separate.

## Install or open Ubuntu on WSL2

Microsoft documents the installation shortcut for Windows 11 or Windows 10
version 2004 (build 19041) or later. WSL2 needs hardware virtualization and
the Virtual Machine Platform feature. Check your Windows version with
`winver`; verify virtualization in Task Manager or your system documentation
and use [Microsoft's WSL install guide](https://learn.microsoft.com/windows/wsl/install)
for prerequisites and supported troubleshooting. This is a documented
procedure; the project observed an existing WSL2 installation.

From PowerShell, inspect existing distributions:

```powershell
wsl --version
wsl --status
wsl --list --verbose
```

If Ubuntu is missing, use an administrator PowerShell:

```powershell
wsl --install -d Ubuntu
```

Reboot if Windows requests it. Open Ubuntu to complete first launch and create
its Linux username and password. Confirm the Ubuntu row in
`wsl --list --verbose` shows version 2. For WSL1, follow Microsoft's conversion
procedure only for the chosen Ubuntu distribution after backing it up. Leave
container-tool distributions alone. Use `wsl --update` only if the installed
WSL needs updating for these steps. Enter Ubuntu with:

```powershell
wsl -d Ubuntu
```

The remaining Linux commands run in Ubuntu Bash. Windows programs on WSL's
inherited PATH can report an npm version while still targeting Windows.
Prefer the Linux Node directory in PATH and verify Node reports Linux.

## Check host tools and capacity

On Linux or WSL2:

```bash
cat /etc/os-release
uname -m
git --version
python3.14 --version
node --version
npm --version
command -v git python3.14 node npm
type -a npm
node -p "process.platform + ' ' + process.arch"
df -h "$HOME"
free -h
python3.14 -c 'import fcntl'
```

On native macOS use `sw_vers` for the OS and `vm_stat` for memory.
On Windows use PowerShell:

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture, FreePhysicalMemory
Get-PSDrive -PSProvider FileSystem
Get-Command git, py, node, npm.cmd, npx.cmd | Select-Object Name, Source
git --version
py -3.14 --version
node --version
npm.cmd --version
node -p "process.platform + ' ' + process.arch"
```

In WSL, `df` reports filesystem capacity inside the virtual disk. To find the
Windows volume backing Ubuntu, inspect its registered location in PowerShell,
then check free space on that volume. The host volume can fill before Linux
reports low space.

```powershell
Get-ChildItem HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss |
  Get-ItemProperty | Select-Object DistributionName, BasePath
Get-PSDrive -PSProvider FileSystem
```

There is no measured project minimum for memory or disk space.

## Prepare Python, Node and npm

The development runner accepts Python 3.14.2+ in the same series. CI pins
3.14.10 in `.python-version`. Per-Core runtime compatibility is a separate
decision. Ubuntu Python 3.14.4 passed the basic venv and fcntl checks; full
project validation on it remains pending. In Ubuntu install
`python3.14-venv` if missing and available for your Python distribution:

```bash
sudo apt install --no-install-recommends python3.14-venv
(
  set -e
  probe=$(mktemp -d)
  trap 'rm -rf -- "$probe"' EXIT
  python3.14 -m venv "$probe/venv"
  "$probe/venv/bin/python" -m pip --version
)
```

For native Windows, use `winget install --id Git.Git --exact` or the
[official Git installer](https://git-scm.com/download/win). Inspect the
versions for `Python.Python.3.14` and `OpenJS.NodeJS` with
`winget show --id <package-id> --exact --versions`. Install the selected
version with `winget install --id <package-id> --exact --version <version>`.
Use the official [Python](https://www.python.org/downloads/) and
[Node.js](https://nodejs.org/dist/) installers when the pins are absent.
Reopen PowerShell after changes. On macOS or Linux, install the matching
Python and Node releases using a trusted system package or official release
appropriate for your platform and architecture.

Node is pinned to 24.22.3 in `frontend/package.json` (see `engines.node`).
If Linux packages differ, install the [official binary](https://nodejs.org/dist/)
without privileges. The example uses Linux x64; use `arm64` only on a matching
host. Use the repository pin instead of changing it to match a system package.

```bash
(
  set -e
  version=24.22.3
  archive="node-v${version}-linux-x64.tar.xz"
  url="https://nodejs.org/dist/v${version}"
  scratch=$(mktemp -d)
  trap 'rm -rf -- "$scratch"' EXIT
  cd "$scratch"
  curl -fsSLo "$archive" "$url/$archive"
  curl -fsSLo SHASUMS256.txt "$url/SHASUMS256.txt"
  awk -v file="$archive" '$2 == file { print }' SHASUMS256.txt > expected.sha256
  test -s expected.sha256
  sha256sum --check expected.sha256
  mkdir -p "$HOME/.local/opt"
  test ! -e "$HOME/.local/opt/${archive%.tar.xz}"
  tar -xJf "$archive" -C "$HOME/.local/opt"
)
export PATH="$HOME/.local/opt/node-v24.22.3-linux-x64/bin:$PATH"
hash -r
command -v node npm
type -a npm
node -p "process.platform + ' ' + process.arch"
node --version
npm --version
```

To persist the PATH, put the export once in the appropriate shell startup
file (such as `~/.bashrc` for an interactive Ubuntu Bash). Update it when
switching pins. Remove only an obsolete user-local version directory which
you have confirmed is unused. Do not mix Windows and Linux Python environments,
Node binaries, node_modules or browser installations.

## Clone, prepare and validate

Clone outside your development checkout and any lab mount. In WSL use the
Linux home filesystem; avoid executing this workflow under `/mnt/c/`.

```bash
cd "$HOME"
git clone --branch feature/initial-integration --single-branch https://github.com/jpg-homeassistant/ha-battery-manager.git dbm-validation-linux
cd dbm-validation-linux
# Supply the full reviewed SHA when prompted.
read -r -p "Reviewed full SHA: " sha
git switch --detach "$sha" &&
  test "$(git rev-parse HEAD)" = "$sha" &&
  test -z "$(git status --porcelain)"
```

On Windows use the same clone and checkout commands in PowerShell, using
`Read-Host 'Reviewed full SHA'` for the SHA and checking `$LASTEXITCODE`
after checkout. Check `git rev-parse HEAD` and `git status --porcelain`.
Each candidate must match its exact SHA. Enter the checkout root to run
the following commands.

```bash
python3.14 scripts/dev.py setup-all &&
python3.14 scripts/dev.py self-test &&
python3.14 scripts/dev.py full
```

### Reuse and check Chromium

`setup-all` checks platform compatibility before preparing `.venv`,
`.venv-ha`, locked npm packages and the pinned Chromium browser. Repeated
setup verifies compatible Python interpreters, exact direct pins and
`pip check` before reusing an environment. It completes missing packages
and repairs missing pip or an incomplete venv configuration where safe.
If an interpreter is incompatible or its launcher link is broken, move
that environment aside explicitly. Setups do not delete it. Changed
requirements invalidate the preparation fingerprint. An existing Core
environment without a fingerprint reconciles the pinned constraint once;
pip may fetch the constraints file even when the packages already satisfy
it. This is not a byte audit of the installed Python tree.

The npm check requires compatible native Node, lock metadata, matching
installed package versions and an offline `npm ls --all`. Locked optional
packages may be absent. Installed optional packages still must match
their metadata and npm's graph. Loading Vite's Rolldown and Lightning CSS
dependencies then verifies that their own platform/architecture/libc
selection works, including any fallback the loaders support, without
compiling anything. This detects a missing or unusable active binding even
when npm treats it as optional. Missing or inconsistent evidence triggers
the official clean `npm ci`. These checks
are not an exhaustive audit of every installed file. A successful pinned
Chromium launch reuses its installation; only an absent executable leads
to `playwright install chromium` during explicit setup. Neither doctor
nor validation installs dependencies.

On Ubuntu/WSL2, Playwright's pinned Linux dry-run simulates the APT install
and exits nonzero when packages are missing. Windows dry-run prints an
installation command, so the script does not use it as a readiness signal.
On macOS and Linux without APT, the minimal launch provides the readiness
check. Every supported path actually starts and closes Chromium without
opening a page. An available command, browser cache or dry-run alone does
not establish that the browser can start.

The owner recovered `libnspr4.so`/exit 127 on Ubuntu 26.04.1 as follows,
from the existing checkout. The middle command is an explicit administrative
action only if the first identifies missing packages:

```bash
cd frontend
npx --no-install playwright install-deps --dry-run chromium
npx --no-install playwright install-deps chromium
npx --no-install playwright install-deps --dry-run chromium
cd ..
python3.14 scripts/dev.py frontend-doctor
```

The owner observed 40 missing packages and then “All system dependencies
are installed.” No Python reinstall or Chromium download was needed.
If only the executable is missing, use `npx --no-install playwright install
chromium` from frontend (use `npx.cmd` on native Windows) or repeat
`setup-all`. For other launch failures, consult
[Playwright's host requirements](https://playwright.dev/docs/browsers).
The scripts never install OS packages or request elevation. `frontend-doctor`
is separate from Python `doctor` and `core-doctor`.

On native Windows use partial setup and validation from PowerShell:

```powershell
py -3.14 scripts/dev.py setup
npm.cmd --prefix frontend ci --no-audit --no-fund
Push-Location frontend
try { npx.cmd --no-install playwright install chromium } finally { Pop-Location }
py -3.14 scripts/dev.py check
py -3.14 scripts/dev.py self-test
py -3.14 scripts/dev.py frontend-ci
```

Stop and inspect any failing command before continuing. Windows skips
neither Core nor its required coverage silently: `setup-core` and
`setup-all` refuse before installing, and `full` can collect independent
evidence but reports an unsatisfied gate. `core-doctor` checks installed pins,
imports the Core runtime and fixture package, and checks dependencies; it does
not initialize an instance. macOS can use the native partial commands with
`python3.14`, `npm` and `npx`. A successful Core preflight permits attempting
the suite and does not establish macOS compatibility.

`self-test` verifies JUnit serialization and a real deliberate final assertion
failure in grouping. It passes only if the browser runner reports exit 1,
valid JUnit, the exact `DBM_EXPECTED_NEGATIVE_ASSERTION` and three passing peers.
It does not validate the product. `full` installs nothing. It runs independent
tooling and Python coverage, attempts Core coverage when ready, combines only
both same-run datasets, typechecks/builds the frontend, verifies package bytes
and the 65,000-byte cap, and runs all browser fixtures. Packaging requires a
successful build in that run. Other failures do not skip packaging or
independent browser and Python checks. Any unsatisfied required step prevents
the overall pass. Use `build`, `package`, `synthetic`, `coverage`, `test`,
`core` or `core-ci` for a targeted investigation. `package` on its own
checks the existing build output. `format` deliberately edits source;
review that diff before starting a new validation.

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

`results.json` keeps `steps` for available numeric exit codes and
`blocked_steps` for blocked names. The new `step_states` and `step_details`
distinguish passed, failed, blocked, not run and infrastructure error.
`test_totals` now counts actual cases only, including framework skips,
case errors, and the verified expected failure of self-test. A suite that
never started contributes no cases. Platform, tool versions where checked,
run ID, elapsed time, SHA, dirty flag and input fingerprint identify evidence.
Tool failure excerpts are bounded and filtered; review before sharing.
Filtering is heuristic. Technical browser startup, lab readiness and pytest
collection records can remain in JUnit and are excluded from functional
case counts. A failure during an individual test's fixture setup is a case
error. The JUnit serialization check is reported as a tooling step.
The expected negative assertion still requires all four planned fixtures.
Browser launch diagnostics retain missing library names and exit codes
when available. Full launch arguments and private lab diagnostics are omitted.
`quality-summary.md` records check status.
Suite subdirectories contain native JUnit. The frontend subdirectory
also contains the verified package and size metadata when applicable.
The manifest starts incomplete and can pass only after successful required
checks and an unchanged identity. Failed, partial, missing or stale required
steps cannot pass a gate. Legitimate Python framework skips are counted
separately; an entirely skipped suite cannot pass. All planned browser cases
remain required. Diagnostic output may survive a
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

## Update, recover or clean up

Record the current SHA, check for changes, then use
`git fetch origin feature/initial-integration` and
`git switch --detach <reviewed-full-SHA>`. Verify exact HEAD and a clean tree.
Compare the two SHAs using:

```bash
git diff --name-only OLD_SHA NEW_SHA -- .python-version requirements/ frontend/package.json frontend/package-lock.json
```

Substitute the two actual commits. Keep environments in the same checkout
if platform, interpreter, requirements and lockfile are compatible. Restart
only the failed setup stage: `setup`, `setup-core`, `npm ci` in frontend,
or Playwright browser installation there. Preserve separate reports for
earlier runs. An interrupted or partial report cannot satisfy a later gate.
Rerun the affected scope first if diagnosing a failure, then run one full
candidate check when required.

To reclaim space, verify you are at the intended validation checkout root
and keep `test-results/` and evidence. Remove repo-local environments only
when no validation uses them. In Bash, use `pwd`, `git rev-parse
--show-toplevel`, and `rm -rf -- .venv .venv-ha frontend/node_modules
frontend/dist` only after confirming the paths. In PowerShell, inspect with
`Get-Location` and `git rev-parse --show-toplevel`. Then use
`Remove-Item -Recurse -LiteralPath .venv,.venv-ha,frontend/node_modules,frontend/dist -Confirm`
for the existing paths you intend to remove. Check disk space and
`git status --short` after cleaning.

If you also intend to remove Chromium, run Playwright's
`npx --no-install playwright uninstall` from frontend (use `npx.cmd`
on Windows) **before** removing node_modules. Browser caches may be shared.
Do not pass `--all` as ordinary cleanup. If node_modules is already gone,
leave the cache intact or inspect Playwright's [browser cache guidance](https://playwright.dev/docs/browsers)
and remove only the known unneeded revisions after checking other projects;
do not reinstall Playwright just for cleanup. Purging pip's cache forces
future downloads and leaves installed packages untouched. Leave shared caches,
globally used Git/Python/Node installs, other WSL distributions, container
images, volumes and Home Assistant data alone.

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

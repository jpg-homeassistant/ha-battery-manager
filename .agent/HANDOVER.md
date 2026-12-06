# Active handover — Ubuntu/WSL2 validation

The tooling candidate [aa29fba](https://github.com/jpg-homeassistant/ha-battery-manager/commit/aa29fbad5976aafd51aa55136f696b53eb7d1e28)
was verified at the remote tip of `feature/initial-integration` after its
authorized fast-forward push. This is a fixed publication checkpoint.
The owner has prepared the Ubuntu/WSL2 prerequisites. Project setup and
validation of this candidate are pending.

## Recover current state

Run these read-only commands in the repository:

```bash
git status --porcelain --untracked-files=all
git rev-parse HEAD
git ls-remote --exit-code origin refs/heads/feature/initial-integration
```

Equal SHAs confirm the local HEAD is at the published branch tip. A dirty
tree can contain additional local changes even when the SHAs match. If the
SHAs differ, inspect ancestry before describing the state. The local HEAD
may be ahead, behind or diverged. If a necessary commit object or the
remote is unavailable, record the comparison as unverified. These checks
also apply to detached validation copies. Do not equate any historical SHA
below or in PROGRESS with the live branch tip.

Every future publication requires explicit authorization for the exact
candidate and branch. Verify the clean tree, expected remote tip and
fast-forward relationship before publishing. A past push authorization
does not extend to later documentation or code commits.

## Next safe action

The owner should select the exact reviewed SHA in an independent Linux
checkout and run `setup-all`, `self-test` and `full` as described in
[Validation tooling](../docs/VALIDATION_TOOLING.md). Collect `summary.md`
first; inspect `errors.md` and `coverage-summary.json` as indicated.
See [STATUS](../docs/STATUS.md) for historical Windows evidence and [PLAN](PLAN.md)
for remaining gates. No manual CI, tests, installation, product changes or
publication is authorized by this handover.

# Active handover — Ubuntu/WSL2 validation

Published evidence checkpoint: `d780447e9898068d6857766859b903ecc678be65`.
The owner verified setup reuse and self-test on the existing Ubuntu/WSL2
installation. Full ran 76 successful cases but failed the lint and typing
steps. See [STATUS](../docs/STATUS.md#owner-validation-of-d780447).
The follow-up addresses TOOL-007 through TOOL-011. Recheck live local and
remote state before describing publication or taking action.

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

After specific publication approval, the owner should fetch and select the
exact reviewed SHA in the existing Linux checkout. Preserve its environments,
then run `setup-all`, `self-test` and `full` as described in
[Validation tooling](../docs/VALIDATION_TOOLING.md). Collect `summary.md`
first; inspect `errors.md` and `coverage-summary.json` as indicated.
See [STATUS](../docs/STATUS.md) for historical Windows evidence and [PLAN](PLAN.md)
for remaining gates. No manual CI, tests, installation, product changes or
publication is authorized by this handover.

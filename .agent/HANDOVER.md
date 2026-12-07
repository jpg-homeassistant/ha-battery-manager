# Active handover — native panel alignment

Base e8619f14 is the last verified remote SHA. Owner full evidence
for that SHA is recorded in [Validation](../docs/VALIDATION.md#owner-full-run-at-e8619f14).
The native-alignment changes are local. Use Git below to determine whether
they are uncommitted or present in a single child commit.
Strict types, production build, package verification, translations and
focused Chromium passed. The [candidate record](../docs/VALIDATION.md#native-panel-alignment-candidate)
lists exact evidence and remaining owner checks. CI was not run for
the candidate. No operation is in flight. Authorization is local only.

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

Review the exact candidate against e8619f14 and obtain authorization
for one fast-forward push. The owner then runs full and visual and
functional acceptance in their existing isolated lab. Real HA/E2E
and visual acceptance remain open. No reorganization of docs,
installations, promotion or publication is authorized by this handover.

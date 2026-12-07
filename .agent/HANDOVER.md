# Active handover — HAUI corrective implementation

Remote and local base verified at a0db48c06149b0dcc9ac0bd7866efee044015330
on feature/initial-integration. The exact local checkout was updated from
2c74295, with a clean tree. Latest branch CI visible in GitHub was successful
run 47678757844 at a21f68a3b4d6d7096076c46682556e2097ae8da3.
No CI evidence for this base or candidate.

The HAUI publication checkpoint is the commit containing this record.
Use the live branch comparison below to confirm that it is published.
The owner authorized one commit and one fast-forward push for this increment.
No further publication, installation or real HA operation is authorized.

The bundle is 64,958 B raw, 20,810 B gzip and 42 B below the cap.
Strict types, build, package helper, translation check and four synthetic
fixtures passed in the alternate installed environment, including preview
card styling. Official Python 3.14 frontend validation, candidate CI
evidence, full WSL2 validation and acceptance in real HA remain pending.
See the [final focused evidence](../docs/HA_UI_COMPLIANCE.md#final-focused-validation--2026-12-07).

## Recover current state

Run these read-only commands in the repository:

```bash
git status --porcelain --untracked-files=all
git rev-parse HEAD
git ls-remote --exit-code origin refs/heads/feature/initial-integration
```

Equal SHAs confirm that local HEAD is the published tip. Inspect local
changes separately. If SHAs differ, inspect ancestry before describing
the checkout as ahead, behind or diverged. Record an unavailable remote
or commit object as unverified. These checks also apply to detached
validation copies. A prior push approval does not cover subsequent work.

## Next safe action

Recover the exact publication SHA from the branch and verify a clean
detached checkout in the independent validation copy. Use the existing
Python 3.14 and pinned browser environment to run the official frontend
checks, then record candidate CI evidence, full WSL2 and real HA
acceptance under the owner's separate authorization.

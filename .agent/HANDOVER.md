# Active handover — HAUI-02d candidate

Published baseline `64b886e75c2a9cf47f219595998db511a43a5d50` received
partial owner acceptance. Leading Filters and Cards spacing were
accepted. Mobile vertical menu placement was rejected. The local
candidate corrects anchor resolution, adds a geometry fallback and
uses the pinned Devices chip label fallback. The versioned asset
contract holds and the alternate four-width checks passed. See the
[HAUI-02d evidence](../docs/HA_UI_COMPLIANCE.md#haui-02d-owner-lab-corrections)
for the computed baseline and acceptance checklist.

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

Review the local diff and repeat the owner's 375 × 667 HA comparison
after installing both assets. Commit and publication require separate
authorization. Official frontend, CI, full WSL2, H-03 and real-HA
acceptance remain pending. HAUI-01b remains the urgent follow-up ahead
of HAUI-03. HAUI-04 remains pending.

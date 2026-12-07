# Active handover — HAUI-02b candidate

HAUI-02 was published at `410f120a9b856d35f9baad977822b0fd53a05670`
and partially accepted in the owner lab. HAUI-02b is a local candidate
for native toolbar and dropdown fidelity. See the [audit](../docs/HA_UI_COMPLIANCE.md#haui-02b-native-toolbar-and-dropdown-fidelity)
for findings, upstream evidence and verification status.

HAUI-01b is an urgent functional follow-up before HAUI-03. The current
mobile Home link leaves Batteries. Native Home Assistant opens the
sidebar in place. The external-panel contract, context availability
and direct-entry registration remain unverified. HAUI-02b excludes
navigation implementation. HAUI-04 records the table and group-header
findings.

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

Review HAUI-02b and its synthetic results. Publication requires separate
owner authorization. Official Python 3.14 frontend validation with
the pinned browser, matching CI, full WSL2 validation, H-03 and real-HA
acceptance remain pending.

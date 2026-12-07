# Active handover — shared dropdown styling candidate

The published baseline is `547bb3be33c85db29a06ffca3c5c5b6ababdbf4e`.
HAUI-01 at `c281ba0` remains partially accepted. The owner confirmed
improved alignment, typography, compact view menu and icons, and
identified dropdown corners and item styling as remaining differences.

The shared-dropdown checkpoint applies shared styling to view, grouping
and sorting. Focused alternate checks passed. See the
[dropdown evidence](../docs/HA_UI_COMPLIANCE.md#shared-dropdown-styling-candidate)
for validation boundaries and use the Git checks below to determine
publication state. Internal HA component reuse remains unapproved.

On mobile the owner observed that native Home and Media show the sidebar
hamburger and notification indicator, while Batteries shows an underlined
Home link that displaces the title. Native sidebar navigation remains a
pending HAUI-01 requirement. The public external-panel contract is still
unverified.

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

Verify the published checkpoint with the Git commands above. Official
frontend, CI, full WSL2, H-03 and remaining real-HA gates stay open.
Native mobile sidebar navigation needs public-contract evidence and
separate implementation authorization. The Devices-style toolbar follows
dropdown review. Filters and later blocks remain pending.

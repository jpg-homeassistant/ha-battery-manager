# Active handover — HAUI-02e candidate

Published baseline `c0fb445d35d2b98cf6b83022443265bf7edb03e7` received
partial owner acceptance. Vertical placement and improved typography
were confirmed at 375 × 667 CSS px. Viewport-centered mobile menus
were rejected. The local candidate aligns Grouping and Sorting to their
triggers, shifting only at a viewport boundary. Existing vertical
positioning, typography and versioned assets are preserved. Alternate
four-width checks passed. See the [HAUI-02e evidence](../docs/HA_UI_COMPLIANCE.md#haui-02e-mobile-horizontal-dropdown-anchoring).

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

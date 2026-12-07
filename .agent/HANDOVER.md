# Active handover — HAUI-01 published and partially accepted

HAUI-01 was published on `feature/initial-integration` at
`c281ba04874355ffac3746f8ee8671dda6f1ddf4`. The owner reported improved
header alignment, typography, compact view menu and icons. Dropdown
corners and item styling still diverge from native Home Assistant.
This is partial visual acceptance.

The published focused alternate checks are recorded in the
[HAUI-01 evidence](../docs/HA_UI_COMPLIANCE.md#haui-01-header-and-view-overflow).
Official frontend and matching CI evidence for HAUI-01, full WSL2
validation of that runtime, remaining real-HA checks and H-03 stay open.
Internal HA component reuse remains unapproved.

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

With separate owner authorization, address shared native-aligned dropdown
styling first, then the Devices-style toolbar. Filters and later visual
blocks remain pending. Use the existing source register, component catalog
and owner checklist. This checkpoint authorizes no subsequent implementation.

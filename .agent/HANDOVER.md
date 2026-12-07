# Active handover — HAUI-02c toolbar and dropdown candidate

HAUI-02b was published at `a158f17b186446e0bf5c52145503c6f5b41cb9a7`
and partially accepted in the owner lab. HAUI-02c is the local toolbar
and dropdown containment candidate. See the [audit](../docs/HA_UI_COMPLIANCE.md#haui-02c-toolbar-and-dropdown-viewport-containment)
for owner observations, source evidence and validation.

The owner approved separate non-executable CSS. This candidate keeps
template rewriting and property mangling removed. Vite emits a
content-hashed stylesheet beside the stable JS entry. Missing or
unusable CSS shows a reload diagnostic without opening inventory
subscriptions. The alternate four-width checks passed. JavaScript is
56,434 B raw, with 8,566 B headroom. See the
[permanent asset contract](../docs/FRONTEND.md#packaged-panel-assets).
The official owner lab must verify direct entry and warm-cache upgrade
behavior, including reload recovery.

The sequence is HAUI-02c review and owner visual validation, urgent
HAUI-01b native sidebar navigation, HAUI-03 integrated desktop filters
and mobile sheet, then HAUI-04 responsive list and group styling.
The sidebar contract, context availability and direct entry remain
unverified. A larger lab dataset for vertical scrolling, grouping,
filtering and pagination is deferred.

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

Review the local diff and reproduce the owner lab checklist. Commit,
publication and later implementation require separate authorization.
Official Python 3.14 frontend validation with the pinned browser,
matching CI, full WSL2 validation, H-03 and real-HA acceptance remain
open.

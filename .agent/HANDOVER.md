# Active handover — HAUI-01 header and view overflow

The GOV-001 checkpoint `1d11272b3af2601172f7c11706452858986c7d20` is
published on feature/initial-integration, with parent `9f25c19`.
The local and remote tips matched and the starting tree was clean.
The HAUI-01 candidate is local. The owner authorized focused alternate
frontend checks. No commit, push, installation, lab access or CI
dispatch is authorized.

The accepted scope is the header and view overflow. Settings and
the narrow Home link remain direct. Internal HA component reuse is
unapproved. Devices toolbar, grouping, filters and later visual blocks
remain outside this increment. The owner rejected visual acceptance of
runtime baseline `0ea2ab2`; H-03 and earlier lab gates remain open.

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

Review the HAUI-01 diff against 1d11272 and the
[header evidence and checklist](../docs/HA_UI_COMPLIANCE.md#haui-01-header-and-view-overflow).
Publication and real HA acceptance need separate authorization.

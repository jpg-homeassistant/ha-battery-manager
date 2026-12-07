# Active handover — HAUI structural correction

Local and remote baseline verified at df17ceefd2d11c1a9690314a472f6a27bca31524
on feature/initial-integration. The starting detached worktree was clean.
Owner official frontend and full WSL2 passed for that SHA, and owner visual
acceptance failed. See [STATUS](../docs/STATUS.md#owner-validation-of-df17cee-and-structural-follow-up).

The structural candidate is uncommitted. No publication, CI dispatch,
dependency installation or real HA operation is authorized. No operation
is in flight. Strict typing, build, package, translations and all four
fixtures passed in the alternate installed environment. Bundle: 64,977 B
raw and 20,925 B gzip; 23 B under the raw cap. Python 3.14 and the pinned
browser pair are unavailable here. See [structural correction](../docs/HA_UI_COMPLIANCE.md#structural-correction).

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

Review the complete local diff against df17cee, verify the current
remote if authorization is granted, and obtain separate owner approval
before any commit or push. Use the existing owner lab for the Media and
Devices comparison after publication and record the exact candidate SHA.

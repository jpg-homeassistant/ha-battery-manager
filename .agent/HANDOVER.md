# Active handover — GOV-001 evidence-first governance

Published documentation checkpoint
`9f25c1933806d77f29c152f90d3d067ecc4a8d4f` on feature/initial-integration
has direct parent `0ea2ab292893fc35aeb220719e77d58b849f5ba2`.
The owner authorized its fast-forward publication. Its 16-document diff
changed no application code or runtime assets. The owner reported a clean
detached checkout after publication. This task independently confirmed the
same local and remote tips, the direct parent and a clean starting tree.

The current GOV-001 refinement is local and uncommitted. Authority is
documentation-only; further publication requires separate approval.
No operation is in flight. Evidence policy and stale publication
statements were reconciled. No application validation, installations,
CI dispatch or laboratory operations were performed.

The runtime baseline remains `0ea2ab2`: H-01 and H-02 passed owner
official frontend/full WSL2 checks. Owner real-HA visual acceptance
failed. H-03, matching CI evidence, mobile query failure, nonmodal dialog
coexistence and full functional acceptance remain open. See
[exact evidence](../docs/VALIDATION.md#owner-validation-of-0ea2ab2).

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

Review the GOV-001 documentation-only diff against 9f25c19. Obtain separate
approval before any commit or push. The next technical work is Media
header and overflow contract investigation, subject to owner approval.
Use the [catalog](../docs/HA_UI_COMPONENTS.md) and
[evidence procedure](../docs/RESEARCH.md#evidence-first-verification).
Internal component reuse remains unapproved.

# Active handover — isolated laboratory acceptance

Published evidence checkpoint: `a7628dac1dbab796b0cbe2686605b9f25eb6da2e`.
The owner verified setup reuse, self-test and full on Ubuntu/WSL2. The
repository-only documentation cold start passed with a minor platform
recommendation observation. See [STATUS](../docs/STATUS.md) and
[Validation](../docs/VALIDATION.md#repository-only-documentation-cold-start-at-a7628da).
Use the live Git comparison below for publication state.

## Recover current state

Run these read-only commands in the repository:

```bash
git status --porcelain --untracked-files=all
git rev-parse HEAD
git ls-remote --exit-code origin refs/heads/feature/initial-integration
```

Equal SHAs confirm the local HEAD is at the published branch tip. A dirty
tree can contain additional local changes even when the SHAs match. If the
SHAs differ, inspect ancestry before describing the state. The local HEAD
may be ahead, behind or diverged. If a necessary commit object or the
remote is unavailable, record the comparison as unverified. These checks
also apply to detached validation copies. Do not equate any historical SHA
below or in PROGRESS with the live branch tip.

Every future publication requires explicit authorization for the exact
candidate and branch. Verify the clean tree, expected remote tip and
fast-forward relationship before publishing. A past push authorization
does not extend to later documentation or code commits.

## Next safe action

After publication of the exact reviewed SHA, the owner should recreate
the lab container and network using the
[LAB-001 recovery procedure](../docs/VALIDATION.md#recreate-only-the-existing-lab-project).
Preserve the named volume and cached image. Confirm the loopback binding,
TCP connection and existing configuration before resuming functional
acceptance. LAB-002 and LAB-003 are recorded separately. No lab test,
installation, promotion or publication is authorized by this handover.

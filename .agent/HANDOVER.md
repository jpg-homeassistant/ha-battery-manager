# Active handover — HAUI and DOC-001

Published baseline: `2c7429565c808183fa99c1bd5c78db92425a783e` (feature/initial-integration). Owner full evidence at e8619f14 is historical; focused native-alignment checks were reported passed, candidate CI and owner acceptance pending. Current objective: documentation-only HAUI consolidation. No repository write or test authority is implied. Local state unknown to remote reviewer. No operation in flight in this preparation.

## Current checkpoint

- Objective: external DOC-001 v3.2 final candidate; publication authorization pending.
- Authority: owner ratification 2026-12-07, [ADR-0014](../docs/adr/0014-common-toolbar-and-haui-priority.md); no application, commit, push or functional work.
- Remote baseline: `2c7429565c808183fa99c1bd5c78db92425a783e`; last independently verified historical CI `667d289` run 47677276383; no candidate CI evidence.
- Local state: owner reported clean detached documentation checkout at baseline and clean validation checkout at e8619f14 during materialization; current state unknown until inspected.
- Last completed step: v2 independent audit APTO CON CORRECCIONES and owner ratification; v3.1 independent reauditing: fit with minor corrections; C-01 and C-02 corrected in v3.2; C-03 static projected-tree link review completed, three STATUS anchors corrected; not applied.
- Operation in flight: none in repository; external review pending.
- Passed: v2 integrity and reported focused baseline checks; failed: no new execution failures reported; pending: exact publication authorization, HAUI technical review and owner acceptance; not run: new integration tests, CI or lab.
- Blockers: sidebar public contract, applicable audit closure, 28-byte bundle margin, exact publication approval. Next: obtain exact publication approval before application.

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

Inspect actual HEAD and candidate diff, confirm the reviewed candidate hashes and obtain exact publication authorization. Then separately authorize Codex corrective implementation; owner full WSL2 and isolated HA acceptance follow. See [Frontend](../docs/FRONTEND.md) and [audit](../docs/HA_UI_COMPLIANCE.md). No installs, promotion or publication implied.

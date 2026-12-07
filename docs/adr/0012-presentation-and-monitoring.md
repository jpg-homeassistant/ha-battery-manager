# ADR-0012: Presentation is not monitoring

Status: Accepted (retrospective record, 2026-12-06)

**Current scope:** Ordering placement alone was superseded by [ADR-0014](0014-common-toolbar-and-haui-priority.md) on 2026-12-07. All other decisions remain accepted. The original decision below is preserved as historical evidence.

## Context

Personal UI choices must not change shared battery supervision.

## Decision

Keep grouping in toolbar, ordering in filter draft, restrictive filters independent of search and presentation. Advanced mode is personal and off by default; informational links do not affect evaluation. Preserve warnings and permissions.

## Consequences

Hidden fields remain available in details; actual HA visual acceptance remains pending.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [frontend/src/panel.ts](../../frontend/src/panel.ts)
- [docs/SPECIFICATION.md](../../docs/SPECIFICATION.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).

## Authorization provenance

Decision recorded on 2026-12-06 in project documentation and historical branch checkpoints. The owner-reported approval is retrospective; no independently verifiable approval artifact is available here. Implementation commits and CI establish implementation/evidence, not independent authorization. Approval is limited to the decision and scope described above; new scope requires separate approval.

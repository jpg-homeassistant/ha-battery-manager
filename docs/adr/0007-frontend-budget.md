# ADR-0007: Frontend size budget

Status: Accepted (retrospective record, 2026-12-06)

## Context

The previous raw bundle cap was 60,000 bytes. The owner authorized 65,000 bytes for the offline catalog increment after measurement.

## Decision

Enforce cap in existing CI; reuse code and simplify before requesting any increase. Do not sacrifice security, accessibility, translations or notices.

## Consequences

The bundle cap remains enforced in CI. Additional increases require explicit owner approval.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [AGENTS.md](../../AGENTS.md)
- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [docs/STATUS.md](../../docs/STATUS.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).

## Authorization provenance

Decision recorded on 2026-12-06 in project documentation and historical branch checkpoints. The owner-reported approval is retrospective; no independently verifiable approval artifact is available here. Implementation commits and CI establish implementation/evidence, not independent authorization. Approval is limited to the decision and scope described above; new scope requires separate approval.

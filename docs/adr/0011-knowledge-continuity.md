# ADR-0011: Documentation and agent continuity

Status: Accepted (retrospective record, 2026-12-06)

## Context

Temporary agent records are removed before squash merge.

## Decision

Maintain permanent docs, ADRs, traceability and status; reconcile changes and cold-read affected docs; transfer lasting knowledge before authorized .agent removal. Require independent context-free review before initial merge. **Owner clarification (2026-12-06):** the repository is the source of truth even if all ChatGPT/Codex conversations disappear. A cold agent given only the repo URL and branch must discover AGENTS and progressively recover the implemented state, decisions, authorizations, constraints, blockers and next safe action from committed sources, independently of chats. On active temporary branches, keep .agent checkpoints current **during** work, not only at completion; publish recovery checkpoints only within owner-authorized push scope. After temporary records are removed, the permanent tree must still support cold project, feature, hotfix and review onboarding. A generic resume request grants no new implementation authority.

## Consequences

Self-review is not independent; keep review proportional and no new workflow solely for documentation.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [AGENTS.md](../../AGENTS.md)
- [docs/DEVELOPMENT.md](../../docs/DEVELOPMENT.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).

## Authorization provenance

Decision recorded on 2026-12-06 in project documentation and historical branch checkpoints. The owner-reported approval is retrospective; no independently verifiable approval artifact is available here. Implementation commits and CI establish implementation/evidence, not independent authorization. Approval is limited to the decision and scope described above; new scope requires separate approval.

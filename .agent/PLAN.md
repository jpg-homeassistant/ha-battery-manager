# Initial integration plan

Historical planning and evidence remain in Git and [PROGRESS](PROGRESS.md). Current functional baseline: a1d8b06bb4ac916925987c35f0a90eb325884a59. See [Status](../docs/STATUS.md) and [Roadmap](../docs/ROADMAP.md).

1. Consolidate permanent documentation, ADRs and traceability; reconcile contradictions and cold-read affected documents.
2. Owner reviews latest panel in existing isolated lab; record exact environment and evidence. Resolve scoped defects only with authorization.
3. Independent context-free review completed; verify focused corrections and final transfer.
4. Review all initial merge gates in [Testing](../docs/TESTING.md), obtain explicit owner approval, remove .agent only when authorized, validate final tree and CI. No merge or release authorization implied.
5. Follow separately authorized roadmap increments.

No cloud HA/Docker, new dependencies, protected branch changes or compatibility activation. Preserve 60,000 raw byte cap. Reuse evidence and batch checks.

The focused documentary audit closed as documentarily suitable, with final tree inspection still pending. The stabilization candidate has a synthetic regression that reproduces the grouping reset on the previous bundle, corrected panel controls, and a tested authorized-inventory availability facet. See [lab and observation procedure](../docs/VALIDATION.md#stabilization-and-experimental-validation). Pause feature work after the candidate CI. Production evaluation, compatibility activation and final continuity cleanup remain separately authorized.

# ADR-0014: Common toolbar ordering and HAUI priority

Status: Accepted by owner on 2026-12-07. The decision was recorded in the published DOC-001 policy at `a0db48c`. The consolidation and follow-up evidence were published at `9f25c1933806d77f29c152f90d3d067ecc4a8d4f`. The former external-candidate status was a preparation milestone.

## Context and decision

[ADR-0012](0012-presentation-and-monitoring.md) remains historical authority except for its placement of ordering in the filter draft. The owner expressly ratified ordering in the common toolbar on 2026-12-07, matching the published baseline `2c7429565c808183fa99c1bd5c78db92425a783e`. This supersedes only that placement decision; filtering draft semantics and presentation/monitoring separation remain unchanged.

The owner also expressly ratified HAUI-REQ-001–010 and the sequence: DOC-001 and applicable HAUI audit, separately authorized frontend correction, then full owner WSL2 and real HA acceptance. No acceptance gate is waived.

## Authorization record

Source: explicit owner ratification dated 2026-12-07, recorded here retrospectively from the direct instruction; no independent signed approval artifact is available. The owner authorized external preparation of candidate v3 addressing H-01–H-10 only. Application, commits, push and functional changes were expressly excluded. No private conversation is reproduced. See [Frontend](../FRONTEND.md) and [traceability](../TRACEABILITY.md).


## Structural correction follow-up

The owner separately authorized a structural correction on the df17cee
baseline. For inventory filters it supersedes the earlier Apply, Cancel
and Reset interaction: valid edits apply immediately; closing presentation
does not revert them. Desktop uses an inline pane, and mobile uses a
modal bottom sheet. Unrelated configuration drafts remain guarded.


## Design knowledge consolidation

The owner prioritized durable documentation after rejecting the visual
result at 0ea2ab2. See [Validation](../VALIDATION.md#owner-validation-of-0ea2ab2).
The mandatory design procedure lives in [Frontend](../FRONTEND.md#home-assistant-first-design-procedure)
and proposed work sequence in [Roadmap](../ROADMAP.md#ha-ui-work-sequence).
This decision grants no component reuse or implementation approval.

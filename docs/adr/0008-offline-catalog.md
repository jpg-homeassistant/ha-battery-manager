# ADR-0008: Offline battery catalog

Status: Accepted (retrospective record, 2026-12-06)

## Context

Type and quantity should be available without runtime network or mandatory Battery Notes installation.

## Decision

Use a licensed bundled catalog with provenance, manual corrections and explicit uncertainty. Preserve corrections across updates.

## Consequences

The bundled v1 catalog and schema come from the same upstream revision. The original license and individual SHA-256 digests are recorded alongside the files. Runtime opens them in an executor, keeps a manufacturer index and caches a bounded number of metadata matches. A missing or invalid catalog leaves monitoring and manual values available.

Match registry manufacturer and model case-insensitively. Apply partial matching only where the upstream record explicitly declares it. Require supplied record qualifiers to agree and prefer more verified qualifiers, then exact over partial. Equally ranked conflicting records are unconfirmed. An omitted quantity means one for an ordinary catalog entry; manual, ambiguous, rechargeable and nonreplaceable descriptions do not establish a replacement count. Home Assistant's generic device registry provides identity metadata but no reliable cross-integration type or quantity field. Effective values follow manual, explicit reliable native metadata where supported, then catalog, then unknown independently for both fields.

Device metadata can provide an automatic value for a single identified set only when full identity is known and there are no pending sources. Named sets and the automatic default use existing set identity, with separate overrides in the new `device_battery_manager.battery_parts` v1 Store. The assignment and information Stores keep their existing formats. Catalog replacement does not modify user data. On rollback to a version without catalog support, keep the backup and existing Store files. The older build ignores the new file and still reads its existing Stores.

## Maintenance and activation

The [candidate workflow](../../.github/workflows/catalog-review.yml) is read-only and has no enabled schedule. It resolves upstream main to an exact SHA and downloads both JSON resources and the license from that SHA. Identical bytes produce no candidate. Schema assertions or changed license text require human review. Valid changes produce an artifact with updated hashes and an entry-level diff summary in the log. No remote schema references are resolved. No upstream code is executed.

A weekly schedule and a writer still require separate authorization. After adopting the workflow on the trusted default branch, confirm the prospective actor can trigger the actual required PR checks and satisfies the same-repository `chore/*` route to `develop`. Writes must come from a separately approved identity; GitHub-generated tokens commonly suppress subsequent ordinary workflow triggers. Do not grant permissions merely to create a PR that cannot be checked. Compare candidate hashes against the current branch and check for an existing open catalog update PR before proposing another. Preserve human review and the existing branch gates.

See [provenance](../../custom_components/device_battery_manager/catalog_data/provenance.json), [Marketplace and compatibility](../COMPATIBILITY.md), and the [current status](../STATUS.md).

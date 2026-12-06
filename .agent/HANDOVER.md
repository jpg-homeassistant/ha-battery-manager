# Active handover — feature/initial-integration

**Published branch checkpoint:** `667d289316d572296d7bdfc3a537000a3a5e96d4` (2026-12-06), [CI 47677276383](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383): seven jobs successful (Core, frontend, branch policy, three platform-quality jobs, foundation gate). This is the functional checkpoint **before** the following documentation-only continuity correction. Always inspect the current Git HEAD and workflow run: these SHAs are historical anchors, not a substitute for checking HEAD.

**Current decision:** The last authorized implementation increment has ended. **No further feature implementation or merge is authorized by a generic resume request.** Priority is self-sufficient, context-free repository recovery and owner review. Read [AGENTS.md](../AGENTS.md), [Status](../docs/STATUS.md), [Roadmap](../docs/ROADMAP.md), [Traceability](../docs/TRACEABILITY.md), [ADR-0011](../docs/adr/0011-knowledge-continuity.md) and relevant task documents. Repo and branch must suffice; conversations must not be needed.

## Implemented and evidenced at the functional checkpoint

- Catalog offline from pinned Battery Notes; separate manual metadata Stores. Joint automatic/custom type-and-quantity editor; legacy partial values preserved until explicit replacement; orphan manual metadata remains separately keyed on reassociation.
- Shared user-defined display names, including duplicate handling; original names preserved; contextual information editor, grouped presentation and preference switches corrected. Chromium synthetic tests passed; the owner previously confirmed view grouping retention and full-row modal activation. **UX-001 switch alignment is not yet owner-accepted.**
- Panel EN/ES external JSON localized by current user, with exact/base/English fallback and stale-request/caching safeguards; shipped JavaScript **61,798 raw / 19,720 gzip**, cap **65,000 raw** (3,202 margin). Sidebar title remains in server language. See [ADR-0013](../docs/adr/0013-panel-localization.md).
- Authenticated native `device_battery_manager.get_batteries` action returns ACL-filtered confirmed sets and pending readings. It fails closed for calls lacking a user identity. **Unattended triggers, global attention events and three Blueprints are blocked** until the owner approves a secure, revocable authorization model; no unattended workaround is authorized. See [AUTOMATIONS](../docs/AUTOMATIONS.md).
- Reported final test evidence: 40 quality tests on each configured platform, 12 Core tests in-memory; frontend synthetic Chromium. GitHub CI success independently checked. No real-HA acceptance for the newest changes.

## Immediate next safe action for a new agent

1. Read-only: check branch HEAD, `git status`, exact commit and matching CI; inspect this HANDOVER, PLAN and PROGRESS plus permanent docs. Identify any unpublished work and distinguish it from the remote checkpoint.
2. Summarize implemented vs tested vs owner-accepted vs blocked; explicitly note authorization boundaries and stale documentation if present.
3. **Await owner authorization** for any next implementation, laboratory commands, new locales, unattended security design or branch promotion. An owner-controlled isolated HA lab must check UX-001, orphan reassociation, legacy partial edits, EN/ES, live state formatting, actual permissions, restart/reload, accessibility and performance.
4. Before initial merge, transfer all durable knowledge into permanent docs, obtain context-free independent audit, confirm final tree excludes `.agent/`, complete actual lab and merge gates, and get explicit owner approval.

**Prohibitions:** no cloud HA/Docker, production installation, new deps, protected branch/ruleset modifications, minimum-version changes, compatibility schedule activation, automatic catalog schedule, merge, release or deletion of `.agent/` without separate approval. `main` and `develop` were both foundation-only at `f11d674d63ccaa071ee34323a820a29c2ff148e1` when last checked; recheck before relying on this.

## Current recovery fields — documentary consolidation

- Active objective: close documentary findings H-01–H-11 from independent audit of 4b4d405; owner authorized documentation-only consolidation.
- Remaining authority: this consolidation and its feature-branch publication only; no further implementation, local execution, promotion or standing checkpoint permission.
- Last verified remote before consolidation: 4b4d40587fcf23d6bb7499bd4be2b040c9c162ce, CI 47677764379 successful. Resolve actual HEAD and matching CI on resume.
- Local/unpublished work: remote-only editing; other workspaces unknown.
- Operation in flight: none known after publication; verify ref and CI, do not repeat writes blindly.
- Last completed step: independent static audit supplied by owner, favorable with conditions.
- Next safe step: verify published diff/CI and request independent follow-up of all eleven findings.
- Tests: no new local/browser/HA execution; prior functional evidence unchanged.
- Blockers: independent closure, actual lab, final transfer and unattended authorization design remain pending.

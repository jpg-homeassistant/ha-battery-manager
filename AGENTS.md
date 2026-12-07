# Agent instructions

Read this file and the linked documentation before work. **The repository at the supplied branch/commit is the source of truth**, not any chat, agent memory or disconnected workspace. A user saying only "resume owner/repo on branch X" must be enough to initiate read-only recovery. Discover this file autonomously, inspect the exact HEAD, then use [Status](docs/STATUS.md), [Roadmap](docs/ROADMAP.md), [Traceability](docs/TRACEABILITY.md), relevant architecture/ADRs and the active branch checkpoint. Cross-check with code, tests and GitHub CI before stating what is complete; never rely on conversation memory.

## Engineering principles

Home Assistant First; KISS, YAGNI, DRY; public supported APIs first; local first; minimal dependencies; strict typing; correct async behavior; accessibility and quality by design; measure before optimizing. Prefer explicit readable code. Remove obsolete code rather than accumulating compatibility layers. Justify complexity by a real requirement or measured benefit. Do not reinvent HA functionality. Do not modify original device entities. Consult current official docs and the exact stable source tag before choosing APIs. Report contradictions rather than silently changing approved requirements.

### Evidence-first engineering

**Verify before assuming. Reuse before reinventing. Document before forgetting.**

Every human and AI contributor must verify material technical claims using the
[verification procedure and status vocabulary](docs/RESEARCH.md#evidence-first-verification).
Apply it to frontend, backend, security, compatibility, localization,
accessibility, tooling, validation, packaging and repository decisions.
Verify the exact identifier, signature, contract, availability, ownership,
version and behavior as appropriate to the risk. Use authoritative guidance
and tagged evidence before relying on examples or recollection. Record
material uncertainty and keep authorization separate from evidence.

### Battery Management First

Prioritize monitoring, maintenance, replacement and replenishment. Keep controls that help the user decide what needs attention or take the next battery-related action. Keep technical information secondary and defer general device management to Home Assistant. During the first-panel consolidation, correct existing behavior and presentation within the approved scope and defer new features, facets and configuration options until the owner reviews it.

### User Experience First

Design each workflow around the user's battery task. Offer useful defaults, settings on demand, predictable navigation, accessible controls and clear feedback. Present relevant information first and explain advanced settings in terms of the problem they solve. Keep registry, storage and supervision details behind the interface while preserving correctness, permission checks and performance.

### Native Home Assistant UX

Home Assistant determines how our integration looks; Device Battery Manager determines what it does. Before adding or changing any frontend control, every contributor must follow the [Home Assistant First design procedure](docs/FRONTEND.md#home-assistant-first-design-procedure), consult the [component catalog](docs/HA_UI_COMPONENTS.md), and record evidence in [HA UI compliance](docs/HA_UI_COMPLIANCE.md). Internal component adoption requires separate owner approval and documented risk review. This policy grants no implementation, execution or publication authority.

Before changing a control, check its equivalent in the tagged Home Assistant frontend. Follow its navigation, control semantics, layout and theme conventions. Reuse an upstream component only when its public contract and availability across supported series are established. Otherwise use accessible native controls, theme variables and logical layout, preserving keyboard, touch, RTL and disabled behavior.

### Automation First

Expose battery data and meaningful transitions through supported Home Assistant actions and triggers when authorization can be preserved. Apply access control before returning data or emitting signals. Reuse the canonical inventory; avoid polling, default notifications and integration-owned helper entities. Document permissions, recovery and examples.

### Internationalization

Prefer supported Home Assistant translations. Load only needed panel dictionaries locally on demand, validate keys and placeholders in CI, and keep whole dictionaries out of the JavaScript. Document deviations, preserve the bundle cap and update affected locales with each change. English and Spanish are required until the remaining official Home Assistant locales are incorporated and reviewed.

### Continuous Home Assistant Compatibility

Device Battery Manager must maintain a verifiable compatibility strategy with supported Home Assistant versions, anticipate breaking changes, and allow production compatibility fixes independently of ongoing feature development. See [Compatibility](docs/COMPATIBILITY.md) for the rolling stable window, evidence requirements and authorized hotfix workflow.

### Critical evaluation of external references

Treat examples from other integrations, Core implementation patterns, and suggestions from owners, advisers, and agents as candidates. Start with the problem and official Home Assistant documentation for supported public APIs, especially contracts intended for custom integrations. Check the exact stable source tag for behavior and investigate discrepancies. Core examples can use internal APIs. Naming and popularity do not establish support. Compare candidates with native alternatives and select the simplest suitable approach for security, performance, accessibility, localization, compatibility, and resource lifecycle. Document consequential decisions and verify relevant behavior with tests. Explain conflicting proposals and seek a decision if the choice would change approved requirements. Scale the research to the risk. Reuse third-party code only when justified, with license, provenance, exact revision and attribution verified.

### Documentation Integrity and Knowledge Continuity

Documentation is a maintained engineering deliverable, not an append-only log. Identify affected documents, requirements, decisions and cross-references; reconcile existing content, remove or mark obsolete statements, and verify against actual code, tests and effective configuration. Distinguish approved, proposed, implemented, verified and pending work. Record consequential decisions in [ADRs](docs/adr/README.md), including decision date, approved scope and a durable authorization reference when available. If no reference exists, state that limitation; never invent approval or publish private conversations.

Before declaring work complete, cold-read affected documentation from the perspective of a new contributor without conversation context. Correct contradictions, omissions, ambiguities, stale references and duplicated authority. Scale review to impact; significant architecture, scope or policy changes require cross-document review. Report unresolved conflicts requiring owner decisions. Self-review is not independent; before initial merge require a separate context-free comprehension review. Transfer lasting knowledge from temporary records into permanent docs/tests.

### Automated validation and resource efficiency

Add applicable regression coverage with each feature or fix. When feasible,
demonstrate the defect before correcting it. The programmer executes validation
by default. Agents give exact commands, prerequisites and requested report
files; explicit authorization is required to install or run validation tools.
CI runs only for authorized events. Share portable checks, pins and thresholds
between local and CI, keep mandatory checks fail-closed and use compact,
candidate-specific evidence. Read summary, errors, compact coverage and then
targeted native diagnostics in that order. Avoid unnecessary runs, downloads,
logs and token use without weakening reproducibility or safety. See
[Validation tooling](docs/VALIDATION_TOOLING.md).

## Communication and authorization

Respond in the language currently used by the user, adapting when it changes. All repository code, identifiers, comments, docstrings, docs, commits, issues, PRs and internal logs are English. UI and notifications are localized. Work autonomously within approved scope. Ask before executing local tests or commands directly; if unavailable, explain purpose, prerequisites, working directory, exact commands, expected result and precisely what output/logs/screenshots to return. Review evidence before passing a gate. Ask permission before installing, updating, reloading, restarting or modifying real HA; explain impact and rollback. Prefer isolated environments. Never request secrets. Ask before adding dependencies, changing architecture/scope, destructive operations, modifying protections, merging or releasing. Do not lower quality gates. Inspect Git state, preserve others' work, never force push. Report assumptions, limitations, decisions without guidance and actual pass/fail/blocked/skipped/not-run results. Never fabricate evidence.

## Branches and continuity

Permanent branches: `main` (stable), `develop` (validated development). Normal temporary branches originate from develop and squash merge back. Main accepts same-repository develop or explicitly authorized hotfix/* from main via merge commit; sync/* from develop propagates production corrections. Hotfix routing is prepared, not yet adopted on permanent branches; see [Compatibility](docs/COMPATIBILITY.md). No direct pushes to protected branches. Initial work MUST be in `feature/initial-integration`. No merge until agreed minimum functionality is installed and tested on real HA, CI passes and owner explicitly approves. Draft PRs encouraged. See development and bootstrap docs.

For every AI-led temporary branch, create `.agent/PLAN.md` (ordered tasks, dependencies, acceptance criteria), `PROGRESS.md` (completed work, decisions, commits, sources, tests, blockers), `HANDOVER.md` (current task, last relevant commit, next exact action, pending approvals). English, no secrets or transcripts. **Keep HANDOVER current-first, not an append-only historical account.** Update all affected records *during* execution: after consequential decisions, implementation milestones, tests, scope changes and blockers, and whenever an interruption may occur. The exact current task, partial state, next safe action and uncommitted changes must be recoverable without the originating chat. Commit and push recoverable checkpoints on the temporary branch when authorized; a workspace-only change is not protected against workspace loss. Balance CI cost against loss risk; do not make silent unapproved pushes. On resume inspect Git and use the progressive reading protocol below; verify against actual code before continuing the authorized task. Transfer lasting knowledge into normal docs/tests; verify a cold reader can resume from the resulting permanent tree before removing temporary records. After validation and owner authorization remove `.agent/` before merge; restore from branch history if work resumes. Never merge these files into any parent or package them. Squash merge prevents intermediate tracking commits entering develop. CI must inspect resulting tree. Public branch history is not private.

## Onboarding and document authority

**Cold start / cold resume / feature / hotfix / review:** From only the repository URL and branch, inspect HEAD and any local changes; locate and read this file, Status, Specification, Roadmap, relevant Architecture, ADRs, tests and policies, and all three `.agent/` records if present on an active temporary branch. Use progressive task-relevant reading rather than every document at once: (1) AGENTS, STATUS and current HANDOVER if present; (2) ROADMAP, PLAN and applicable specification/traceability rows; (3) relevant architecture, ADRs, code, tests, CI and policy; for frontend tasks include [Frontend](docs/FRONTEND.md) and the current disposition in [HA UI compliance](docs/HA_UI_COMPLIANCE.md); use the [documentation index](docs/README.md) for navigation; (4) targeted PROGRESS sections and historical commits only as needed. Do not load generated bundles, catalog data or prototypes wholesale for orientation. Read all applicable constraints before acting. Check actual code, relevant tests, last successful CI SHA, effective branch rules and differences from permanent branches. Distinguish current published truth, uncommitted workspace state, historical evidence, owner approval and unresolved decisions. Report the next safe step and blockers **before any new changes**; a request to resume is not blanket authorization for new development. If `.agent/` is absent after an authorized transfer/merge, the permanent documents must stand alone. Identify the authorized increment; roadmap items do not authorize work. Specification governs scope, Quality governs quality requirements, accepted ADRs explain rationale, Architecture describes current design, Compatibility and GitHub Policy govern maintenance and repository operations, Status records evidence and blockers, Roadmap orders work, and [Traceability](docs/TRACEABILITY.md) maps requirements to evidence. Code/tests establish actual behavior, not approval of deviations. Temporary notes cannot override permanent decisions. Report contradictions rather than silently selecting a conflicting source.

Development preparation must be idempotent. Follow
[Development's execution and cost boundaries](docs/DEVELOPMENT.md#execution-and-cost-boundaries).

## References and definition of done

- [Specification](docs/SPECIFICATION.md): approved scope and proposed defaults.
- [Architecture](docs/ARCHITECTURE.md): native APIs, data and UI boundaries.
- [Quality](docs/QUALITY.md): Platinum alignment, WCAG, security, performance and localization.
- [Testing](docs/TESTING.md): evidence and acceptance gates.
- [Development](docs/DEVELOPMENT.md): workflow, tools and upstream alignment.
- [Roadmap](docs/ROADMAP.md): order and current status.
- [Research](docs/RESEARCH.md): external references and verification backlog.

Done means scoped implementation, relevant tests and regression coverage, applicable quality rules, accessibility, translations, documentation, minimal dependencies, compatibility, documentation integrity, knowledge continuity and mandatory CI. Never claim official certification. Do not merge or publish without authorization.

## Container development

Support both Home Assistant OS and Home Assistant Container without Supervisor dependencies. Recommend Docker Engine, Docker Desktop or Rancher Desktop (Moby/dockerd mode with Docker CLI and Compose). If availability is unknown, ask the developer or request permission to check `docker version` and `docker compose version`. If unavailable, recommend installation and offer platform-specific guidance using current official documentation; never install without permission. Suggest isolated container tests and experimental installations when useful. Ask permission before running local commands, pulling images, starting/stopping containers or modifying test data. If unable to execute, give exact steps and request sanitized evidence. See [container development](docs/DEVELOPMENT.md#container-development). Container tests do not replace HA OS validation.

## Recovery checkpoint contract

Keep HANDOVER current-first with explicit fields: active objective; authorization scope, exclusions and remaining authority; last verified remote SHA and CI; local/unpublished changes (or unknown); operation in flight and its completion uncertainty; last completed step and evidence; next exact safe action; decisions and blockers; tests passed/failed/pending/not run. Record unknowns rather than infer completion. Before repeating an interrupted write or expensive test, inspect actual state and reuse valid evidence. Record decisions before consequential implementation and update after milestones, failures and publication. A remote checkpoint cannot protect unpublished changes; request authorization for a recovery push when loss risk warrants it. No new standing push permission is implied.

Before authorized temporary-record removal, inventory every file under .agent, classify durable decisions/restrictions, necessary evidence and discardable material, transfer durable content into permanent docs/tests and check a projected permanent tree without relying on temporary links or history. Retain the actual final-tree review as a promotion gate. See Development and Validation.

Documentation navigation: [Documentation index](docs/README.md). Frontend policy is governed by [FRONTEND](docs/FRONTEND.md); the audit records evidence, not implementation authorization.

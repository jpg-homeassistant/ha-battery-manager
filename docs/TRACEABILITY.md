# Requirement traceability

Stable identifiers below are navigation aids for approved requirements, not new requirements. Evidence is scoped to the [status baseline](STATUS.md); inspect actual tests before relying on coverage. Partial means further acceptance evidence is required.

| ID | Requirement | Implementation / evidence | State |
| --- | --- | --- | --- |
| BAT-001 | Native discovery, stable physical-set identity, ambiguity | discovery.py, manager.py; tests/test_battery_discovery.py (`test_ambiguous_sources_and_explicit_sets`, `test_different_origins_and_orphan_are_unassigned`, `test_complementary_sources_form_one_set`) | Implemented; partial validation |
| BAT-002 | Zero, binary low, missing/availability distinct | discovery.py, panel.ts; `test_percent_state`, `test_binary_never_invents_percent` in tests/test_battery_discovery.py; reported SVG checks | Implemented; lab pending |
| SEC-001 | ACL before counts, grouping and paging; admin writes | manager.py, websocket.py; ha_tests/test_backend.py (`test_inventory_query_precedes_pagination_and_excludes_hidden_sources`, `test_websocket_permissions_reload_and_disconnect`, `test_information_links_remain_read_only_and_permission_filtered`) | Implemented; Core evidence, lab pending |
| LIFE-001 | Event-driven lifecycle, no source writes, cleanup | __init__.py, manager.py, panel.py; ha_tests/test_backend.py (`test_discovery_rename_removal_and_reload`, `test_panel_registration_and_removal`) | Implemented; real lifecycle gate pending |
| UX-001 | Native-style panel, filters, grouping, ordering, personal preferences | frontend/src/panel.ts; frontend CI and frontend/tests/grouping.html; synthetic regressions on view switches, preference restoration and switch alignment | Reopened: preference switch alignment; owner acceptance pending |
| UX-002 | Accessible localized controls and RTL | panel.ts, messages.ts, www/locales/, frontend/tests/localization.html, tests/test_panel_translations.py | Partial; full locales/manual accessibility pending |
| DATA-001 | Persistent shared corrections, personal settings separate | manager.py, panel.ts; ha_tests/test_backend.py (`test_websocket_permissions_reload_and_disconnect`, `test_information_links_remain_read_only_and_permission_filtered`); no Store format migration evidence | Implemented; partial validation |
| CAT-001 | Offline licensed catalog, type/quantity corrections | battery_catalog.py, catalog_data/provenance.json, tests/test_battery_catalog.py and the Core catalog override fixture | Implemented; real HA and weekly activation pending |
| MAN-001 | Manual registered/standalone devices and semantic mappings | Specification | Planned |
| NOT-001 | Native notifications, deduplication, recovery and restart | Specification | Planned |
| COMP-001 | Exact rolling stable window, beta preventive | scripts/compatibility.py, tests/test_compatibility.py (`test_environment_and_history_are_exact`, `test_report_classifies_native_job_results`) | Prepared; activation pending |
| GOV-001 | Protected promotion, hotfix and sync routing | scripts/branch_route.py, scripts/github_policy.py, policy tests | Prepared; adoption/approval pending |
| DOC-001 | Documentation integrity and knowledge continuity; context-free repo+branch recovery | AGENTS.md, ADR-0011, STATUS, ROADMAP, .agent/HANDOVER on active branch, PR checklist | Recovery entry points reconciled after latest candidate; independent cold-resume test and final .agent transfer pending |
| FUNC-001 / FUNC-002 | Persistent orphan values and joint mode | Manager, WebSocket, panel, Core orphan and catalogue fixtures | Candidate; lab verification pending |
| FUNC-003 | Shared display name, original name and authorized duplicate context | Manager, WebSocket, panel and Core orphan fixture | Candidate; lab verification pending |
| UX-007–UX-014 | Contextual editor and information rows | Panel and browser regressions | Candidate; owner confirmation pending |
| I18N-001 | Additional information state formatting | Public frontend formatter when supplied, with raw display fallback | Candidate; real HA localization pending |
| AUTO-001 | Response-only battery query | actions.py, services.yaml, Core tests, AUTOMATIONS.md | Authenticated contexts only |
| AUTO-002 | Unattended triggers and Blueprints | AUTOMATIONS.md trust-boundary analysis | Blocked on authorization |

Canonical requirements: [Specification](SPECIFICATION.md), [Quality](QUALITY.md), [Testing](TESTING.md), [Compatibility](COMPATIBILITY.md). Deferred scope is not a failed implementation requirement. Update affected rows when implementation or evidence changes; avoid duplicating detailed test results.

| QUAL-001 | Applicable HA quality scale evidence and quality_scale.yaml | QUALITY.md; custom_components/device_battery_manager/quality_scale.yaml exists at baseline; self-assessment incomplete | Pending; no certification claimed |

P0 audit-specific findings and dispositions: [Validation](VALIDATION.md#p0-continuity-audit-of-4b4d405--2026-12-06).

Validation tooling adds candidate identity / reporting regressions in tests/test_validation_report.py and reuses the four existing browser fixtures. The isolated read-only path targets UX-011, FUNC-001 and FUNC-002. Execution of the new harness remains pending.


### Consolidated owner lab UX feedback

| IDs | Change | Evidence |
| --- | --- | --- |
| UX-015, UX-016, UX-031 | Effective name first, original when different, with a local-only name explanation | Synthetic candidate fixture |
| UX-016–UX-019, UX-027 | Compact information rows, local label editor, eligible options and duplicate prevention | Synthetic candidate fixture |
| UX-020, UX-022 | Read-only automatic parts, unknown values and manual inputs | Synthetic candidate fixture |
| UX-024, UX-026 | Inherited presentation summary and preserved individual drafts | Synthetic candidate fixture |
| UX-011, UX-028 | Save gating, partial failure recovery and status feedback | Synthetic candidate fixture |
| UX-021, UX-023, UX-025, UX-029–UX-031 | Details presentation, secondary controls and scroll separation | Candidate implementation; owner visual review pending |
| UX-033 | Search clear control in the field with stable width and restored focus | Synthetic candidate fixture |
| UX-034, UX-035 | Logical-end group and filter badges with authorized pre-pagination state totals | Synthetic layout fixture; Core regression pending |
| UX-032 | Direct Home Assistant links | Deferred by owner |

See [validation](VALIDATION.md#consolidated-ux-candidate) for evidence and
remaining gates.


### Native panel alignment

| ID | Requirement and evidence | State |
| --- | --- | --- |
| UX-050 | Sticky section header and common toolbar, with preferences and two-view popover. Grouping fixture checks view selection, persistence, search, filters and ordering. | Synthetic verification passed |
| UX-053 | Shared grouping and collapsible list sections over the existing authorized query. Grouping fixture checks disclosure and query continuity. | Synthetic verification passed; owner lab pending |
| UX-055 | Responsive filter dialog, themed controls, retained draft semantics and accessible disclosure. Grouping fixture checks narrow layout, logical side, scrolling and focus return. | Synthetic verification passed; owner visual acceptance pending |

These rows consolidate the header, listing and filter decisions for the
approved native-style increment. Earlier UX corrections remain applicable.

## Native UI requirements

See [Frontend](FRONTEND.md) and [audit evidence](HA_UI_COMPLIANCE.md).

| ID | Requirement | State | Audit IDs (HAUI-AUD-) | Remaining evidence |
| --- | --- | --- | --- | --- |
| HAUI-REQ-001 | Audit applicable official guidance | Static partial | 001–022 | Complete applicability review and exact-version evidence |
| HAUI-REQ-002 | Follow applicable guidance; justify exceptions | Open | 003–007, 011–022 | Resolve deviations or justify exceptions |
| HAUI-REQ-003 | Prefer supported public components | Sidebar contract open | 001, 008 | Verify supported contracts; sidebar mechanism unresolved |
| HAUI-REQ-004 | Inherit themes and design tokens | Runtime pending | 003–005, 011 | Verify inherited tokens and stock/custom themes |
| HAUI-REQ-005 | Centralize owned styles and fallbacks | Implementation pending | 004, 006, 012–017 | Centralize fallbacks; measure packaged bundle |
| HAUI-REQ-006 | Avoid private components and internal DOM | Static favorable; runtime pending | 001, 008 | Review imports, DOM access and navigation contracts |
| HAUI-REQ-007 | Review stable and beta changes | COMP-001 activation unchanged | 009, 021–022 | Use COMP-001 and exact release pairing |
| HAUI-REQ-008 | Validate themes, accessibility and RTL | Owner full WSL2 passed at 0ea2ab2; visual acceptance rejected | 005–007, 011–019 | Real HA re-review; both views |
| HAUI-REQ-009 | Trace guidance to evidence | Audit maintained; review pending | 001–022 | Maintain source register and evidence mapping |
| HAUI-REQ-010 | Mandatory contributor policy | Policy published at a0db48c | 010 | Review AGENTS and cold recovery after the correction |

## HAUI provenance and acceptance ownership

All ten requirements were expressly ratified on 2026-12-07 ([ADR-0014](adr/0014-common-toolbar-and-haui-priority.md)); prior approval provenance is retrospective. The following distinguishes earlier authority from formalization. Static evidence is not runtime acceptance.

| ID | Earlier authority / change | Source and implementation | Closure owner and evidence |
| --- | --- | --- | --- |
| HAUI-REQ-001 | Formalized audit obligation | Official panel/design guidance; audit matrix | Reviewer: individual applicability and tagged evidence |
| HAUI-REQ-002 | Clarification of native UX | AGENTS; audit exceptions | Reviewer: justified disposition per recommendation |
| HAUI-REQ-003 | Preexisting public-contract principle | ADR-0001/0006; panel.py, panel.ts | Reviewer: supported API evidence |
| HAUI-REQ-004 | Expanded theme inheritance | Theming and 2026.11 guidance; panel.ts | Owner: stock/custom dynamic themes |
| HAUI-REQ-005 | Formalized centralized fallbacks | Design foundations; panel.ts | Reviewer: code review and packaged size |
| HAUI-REQ-006 | Preexisting private API restriction | ADR-0006; panel.ts | Reviewer: imports, DOM and navigation review |
| HAUI-REQ-007 | Clarified COMP-001 | ADR-0009; COMPATIBILITY | Owner: exact version evidence and activation approval |
| HAUI-REQ-008 | Expanded existing quality gates | QUALITY; panel.ts and browser fixtures | Owner: WSL2 and real HA accessibility/themes/RTL |
| HAUI-REQ-009 | Formalized traceability | ADR-0011; audit source register | Reviewer: individual evidence and exceptions |
| HAUI-REQ-010 | Formalized contributor policy | AGENTS; FRONTEND | Owner: independent recovery and publication approval |


The [2026-12-07 corrective review](HA_UI_COMPLIANCE.md#corrective-candidate--2026-12-07)
maps the work packages, exact source references and outstanding runtime
evidence. The final candidate has separate [focused build and synthetic evidence](HA_UI_COMPLIANCE.md#final-focused-validation--2026-12-07). Real HA evidence remains pending.


The [structural correction](HA_UI_COMPLIANCE.md#structural-correction)
supersedes the UX-055 presentation and draft interaction described above.
It also updates UX-050 and UX-053. The earlier synthetic evidence remains
historical; owner visual acceptance of df17cee failed.


H-01 and H-02 refine UX-055 with independent accessible disclosure state,
active counts and pending-result feedback. See the [structural review
corrections](HA_UI_COMPLIANCE.md#structural-review-corrections-h-01h-03).
H-03 and owner visual acceptance remain open.


At the published `0ea2ab2` checkpoint H-01/H-02 passed official automated
validation. H-03, mobile failure feedback and nonmodal dialog coexistence
remain owner lab checks. See [exact evidence](VALIDATION.md#owner-validation-of-0ea2ab2)
and the [reuse catalog](HA_UI_COMPONENTS.md) for HAUI-REQ-003/006/007/009.


| Governance ID | Policy | Authority and evidence |
| --- | --- | --- |
| GOV-001 | Evidence-first engineering across contributor decisions | [AGENTS](../AGENTS.md#evidence-first-engineering) and the [operational procedure](RESEARCH.md#evidence-first-verification). Applies to claim assessment and review. Adds no functional requirement or reuse approval. |

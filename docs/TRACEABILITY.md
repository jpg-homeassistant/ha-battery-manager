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

| QUAL-001 | Applicable HA quality scale evidence and quality_scale.yaml | QUALITY.md; deliverable absent at audited checkpoint | Pending; no certification claimed |

P0 audit-specific findings and dispositions: [Validation](VALIDATION.md#p0-continuity-audit-of-4b4d405--2026-12-06).

Validation tooling adds candidate identity / reporting regressions in tests/test_validation_report.py and reuses the four existing browser fixtures. The isolated read-only path targets UX-011, FUNC-001 and FUNC-002. Execution of the new harness remains pending.

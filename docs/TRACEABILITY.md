# Requirement traceability

Stable identifiers below are navigation aids for approved requirements, not new requirements. Evidence is scoped to the [status baseline](STATUS.md); inspect actual tests before relying on coverage. Partial means further acceptance evidence is required.

| ID | Requirement | Implementation / evidence | State |
| --- | --- | --- | --- |
| BAT-001 | Native discovery, stable physical-set identity, ambiguity | discovery.py, manager.py; tests/test_battery_discovery.py, ha_tests/test_backend.py | Implemented; partial validation |
| BAT-002 | Zero, binary low, missing/availability distinct | discovery.py, panel.ts; discovery tests and reported SVG checks | Implemented; lab pending |
| SEC-001 | ACL before counts, grouping and paging; admin writes | manager.py, websocket.py; ha_tests/test_backend.py | Implemented; Core evidence, lab pending |
| LIFE-001 | Event-driven lifecycle, no source writes, cleanup | __init__.py, manager.py, panel.py; ha_tests/test_backend.py | Implemented; real lifecycle gate pending |
| UX-001 | Native-style panel, filters, grouping, ordering, personal preferences | frontend/src/panel.ts; frontend CI, reported synthetic checks | Implemented; final lab pending |
| UX-002 | Accessible localized controls and RTL | panel.ts, en.json, es.json; tests/test_panel_translations.py | Partial; full locales/manual accessibility pending |
| DATA-001 | Persistent shared corrections, personal settings separate | manager.py, panel.ts; Core fixture suite | Implemented; partial validation |
| CAT-001 | Offline licensed catalog, type/quantity corrections | Specification | Planned |
| MAN-001 | Manual registered/standalone devices and semantic mappings | Specification | Planned |
| NOT-001 | Native notifications, deduplication, recovery and restart | Specification | Planned |
| COMP-001 | Exact rolling stable window, beta preventive | scripts/compatibility.py, tests/test_compatibility.py | Prepared; activation pending |
| GOV-001 | Protected promotion, hotfix and sync routing | scripts/branch_route.py, scripts/github_policy.py, policy tests | Prepared; adoption/approval pending |
| DOC-001 | Documentation integrity and knowledge continuity | AGENTS.md, ADR index, PR checklist | Defined; independent audit pending |

Canonical requirements: [Specification](SPECIFICATION.md), [Quality](QUALITY.md), [Testing](TESTING.md), [Compatibility](COMPATIBILITY.md). Deferred scope is not a failed implementation requirement. Update affected rows when implementation or evidence changes; avoid duplicating detailed test results.

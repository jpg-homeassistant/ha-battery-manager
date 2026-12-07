# Roadmap — approved sequence and decision gates

The authoritative current implementation/evidence is [Status](STATUS.md); the branch checkpoint is [HANDOVER](../.agent/HANDOVER.md) only while temporary records exist. A roadmap step is **not** authorization for implementation. Consult [Specification](SPECIFICATION.md) for first-stable scope, [AUTOMATIONS](AUTOMATIONS.md) for the unattended security blocker and [Testing](TESTING.md) for gates.

1. **P0: repository continuity and cold-resume confidence.** Keep published branch checkpoints and current-first handover updated during work; reconcile permanent docs with code/CI. Independently test that repo URL plus branch is enough for safe context recovery without any previous chat. Final `.agent/` transfer/removal remains a separate, owner-approved pre-merge gate.
2. **HAUI knowledge consolidation and separately reviewed design blocks.** The owner rejected the visual result at `0ea2ab2` after official automated validation passed. The source register and component catalog were published at `9f25c19`. Apply [GOV-001](TRACEABILITY.md) before the next separately authorized contract investigation. See [HA UI work sequence](#ha-ui-work-sequence).
3. **Unattended automation decision.** The authenticated native `device_battery_manager.get_batteries` query exists. Do not implement global attention triggers or the three optional Blueprints without an explicit user-approved trust principal, read scope and revocation mechanism that can safely serve unattended executions. Avoid private information leaks, false recovery and polling. No own attention sensor is planned.
4. **Complete localization before the functional-development pause.** EN/ES on-demand architecture exists (ADR-0013). Inventory official Home Assistant supported locales from the exact frontend release, translate variants, test keys/plurals/RTL/fallback and distinguish machine coverage from native-speaker review. This is approved as a future objective, **not an authorization to start another increment now**.
5. **Long-running isolated lab observation and project continuity gate.** After the authorized functional scope is complete enough for the planned pause, observe event churn/reconnect/storage failure, accessibility, resource use and real compatibility. Perform independent cold start/resume/feature/hotfix/review checks.
6. **Further first-stable features, each separately authorized:** manual registered/standalone battery inclusion, explicit entity/attribute mappings, configurable native notification policy, integrated quality/security/compatibility verification. Deferred stock/shopping/predictions remain excluded.
7. **Promotion/release/experimental production are distinct owner decisions.** Initial merge requires real HA evidence, branch rules/CI, knowledge transfer and no `.agent/` in final tree. Do not activate compatibility schedules, change minimum versions or release automatically. Production requires exact HA/SHA, backup/rollback and separate express authorization.

The owner completed consolidated automated validation and a repository-only
documentation cold start at `a7628da`. Isolated laboratory acceptance follows HAUI corrective implementation. Actual interrupted-execution recovery and permanent continuity
transfer remain open. See [Status](STATUS.md) for the evidence boundaries.


**DOC-001 documentation increment.** The [documentation index](README.md) and [frontend policy](FRONTEND.md) provide thematic navigation without moving existing documents. Preserve cold-start and progressive reading, traceability and internal links. The HAUI documentation consolidation was published at `9f25c19`. Independent recovery review remains a promotion gate. File moves remain outside scope.

Owner ratification of current ordering: [ADR-0014](adr/0014-common-toolbar-and-haui-priority.md).


## HA UI work sequence

Proposed sequence for owner approval, informed by the [visual findings](VALIDATION.md#owner-visual-rejection):

1. Header and overflow with Media as reference. Published at `c281ba0` with partial owner visual acceptance. The owner reported improved alignment, typography, compact view menu and icons.
2. Shared native-aligned dropdown styling. Address the remaining divergence in menu corners and item styling.
3. Devices-style toolbar (HAUI-02c). HAUI-02b was published at `a158f17` with partial owner acceptance. Review the corrected leading Filters slot, toolbar controls, card spacing and viewport-contained dropdowns before HAUI-01b.
4. **HAUI-01b — priority mobile sidebar navigation.** The Home link leaves Batteries. Native sidebar access stays in the current panel. Establish a supported external-panel contract before implementation. This work precedes HAUI-03.
5. Desktop and mobile filters (HAUI-03). Review category expansion, icons, checkbox alignment, spacing, clearing, range overflow, horizontal scrolling, H-03 resize, query failures and coexistence with other dialogs.
6. List and grouping (HAUI-04). The owner observed mobile word fragmentation and identified the native responsive list, table typography, sort-arrow placement and group-header styling as review targets. Review lateral margins, row typography and grouped heading geometry without regressing the existing repair.
7. Cards and shared presentation consistency. Check theme inheritance, visual consistency and both selectable views.

Before implementing any block, complete the relevant [component contract
investigation](HA_UI_COMPONENTS.md), present a justified approach, and
obtain owner approval. Complete real-HA visual and behavioral acceptance
for each block. This list describes investigation and acceptance targets,
with no approval to relocate settings or change functionality. Retain
shared grouping and filters, per-view sorting, views, preferences,
pagination, authorization and H-01/H-02. Internal reuse requires separate
approval.

### Future laboratory data

Prepare enough batteries, areas, states and long names to exercise vertical
scrolling, grouping, filtering and pagination in the owner lab. The
four-battery HAUI-02b lab could only confirm horizontal toolbar scrolling.

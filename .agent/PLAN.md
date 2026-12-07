# Active initial integration plan

The permanent [Status](../docs/STATUS.md) and [Roadmap](../docs/ROADMAP.md) govern current state and priority. The current [Handover](HANDOVER.md) is the task restart entry point; [Progress](PROGRESS.md) retains historical evidence. Check actual HEAD/CI before acting.

## Completed, awaiting owner acceptance

1. Foundation, integration discovery, panel, grouped inventory and source assignments; localized EN/ES panel and licensed offline Battery Notes catalog.
2. Joint automatic/custom type-and-quantity editing, orphan metadata, shared aliases and contextual UI fixes; synthetic regression checks.
3. Authenticated `device_battery_manager.get_batteries` action, documented security boundary and examples; userless/unattended calls fail closed.
4. Published functional checkpoint `667d289316d572296d7bdfc3a537000a3a5e96d4` with successful [CI #46](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383).

## Next tasks — no new functional authorization implied

1. **P0 continuity:** reconcile permanent docs and branch checkpoint, confirm that a new agent can resume using only repo+branch, and preserve evidence as a protected Git checkpoint. Do not equate self-review with an independent cold-context test.
2. **HAUI and DOC-001, then correction and acceptance:** complete audit and documentary review, obtain exact publication authorization, separately authorize frontend correction, then owner full WSL2 and isolated HA acceptance. Verify UX-001 switch alignment, modal/persistence/permissions/EN-ES/fallback/orphan reassociation, dark/light, mobile, accessibility, reload/restart and bounded resource use. Obtain authorization before local commands.
3. **Security decision pending:** unattended automation action/trigger/Blueprint access requires an approved principal, explicit scope and revocation model; see [AUTOMATIONS](../docs/AUTOMATIONS.md). No global attention event or own attention sensor.
4. **Later separately authorized work:** complete officially supported HA locales and linguistic validation **before** the prolonged functional pause; reconcile the full stable scope and lab gates. Do not implement on resume alone.
5. **Initial branch promotion:** only after real-HA evidence, independent cold-read audit, permanent knowledge transfer, explicit approval and a final tree excluding `.agent/`. Compatibility activation, main/develop changes and production/release stay separate.

Maintain `.agent/` **during** each authorized execution, at meaningful decisions/tests/blockers, not solely at its end; commit/push checkpoints only when authorized. Never rely on chat history as the source of truth.

## P0 transfer and closure

Use the transfer inventory in Development for all four known temporary files and any later additions. Preserve permanent decisions and evidence, not transcripts or obsolete prototype markup. Independent follow-up must check H-01–H-11 in Validation. Actual removal and final-tree review remain separately authorized pre-promotion work.

## Remaining validation gates

- Automated Ubuntu/WSL2 validation and repository-only documentation cold
  start are complete for a7628da. See [STATUS](../docs/STATUS.md).
- LAB-001 is closed for the owner's Windows/Rancher setup at 602ccff.
  The owner passed full on the consolidated UX base e8619f14.
  Native alignment baseline was published at `2c7429565c808183fa99c1bd5c78db92425a783e`. Next: HAUI/DOC-001 consolidation and corrective implementation before owner acceptance of the resulting candidate. See [Validation](../docs/VALIDATION.md#native-panel-alignment-candidate).
  Real E2E remains pending under separate authorization.
- Preserve actual interrupted-execution recovery, final continuity transfer,
  risk-based coverage and TypeScript coverage, compatibility floors and
  constraints, remaining translations and secure unattended automation
  authorization as separate work.
- Recheck publication state using [HANDOVER](HANDOVER.md). Obtain explicit
  approval for each future commit and destination before any push.

Owner ratification: [ADR-0014](../docs/adr/0014-common-toolbar-and-haui-priority.md). Historical DOC-001 approval; current HAUI state follows below.


## Active HAUI corrective increment

DOC-001 was published at a0db48c. HAUI implementation, independent review
with minor corrections, and alternate focused validation are complete.
This commit is the publication checkpoint; confirm the remote tip using
[HANDOVER](HANDOVER.md). The official Python 3.14 frontend run, candidate
CI evidence, owner full WSL2 and isolated Home Assistant acceptance remain
open. No subsequent increment is authorized by this record.


## HAUI structural follow-up

Owner validation of df17cee passed the official automated gates but
failed visual acceptance. The structural source and alternate focused
checks are complete. Review the local diff and resolve open presentation
and interaction checks before promotion. Preserve official candidate
validation and owner lab acceptance as separate gates.


## Current HAUI documentation checkpoint

1. Preserve published H-01/H-02 and owner evidence at 0ea2ab2.
2. Consolidate official sources, tagged components and the mandatory workflow.
3. Review the documentation-only diff and stop before commit/publication.
4. After separate approval, investigate and review each design block in
   [Roadmap](../docs/ROADMAP.md#ha-ui-work-sequence). Obtain owner approval
   per block and real-HA acceptance before closing it. H-03 remains pending.

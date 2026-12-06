# Active initial integration plan

The permanent [Status](../docs/STATUS.md) and [Roadmap](../docs/ROADMAP.md) govern current state and priority. The current [Handover](HANDOVER.md) is the task restart entry point; [Progress](PROGRESS.md) retains historical evidence. Check actual HEAD/CI before acting.

## Completed, awaiting owner acceptance

1. Foundation, integration discovery, panel, grouped inventory and source assignments; localized EN/ES panel and licensed offline Battery Notes catalog.
2. Joint automatic/custom type-and-quantity editing, orphan metadata, shared aliases and contextual UI fixes; synthetic regression checks.
3. Authenticated `device_battery_manager.get_batteries` action, documented security boundary and examples; userless/unattended calls fail closed.
4. Published functional checkpoint `667d289316d572296d7bdfc3a537000a3a5e96d4` with successful [CI #46](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47677276383).

## Next tasks — no new functional authorization implied

1. **P0 continuity:** reconcile permanent docs and branch checkpoint, confirm that a new agent can resume using only repo+branch, and preserve evidence as a protected Git checkpoint. Do not equate self-review with an independent cold-context test.
2. **Owner lab evidence:** verify UX-001 switch alignment in real HA, modal/persistence/permissions/EN-ES/fallback/orphan reassociation, dark/light, mobile, accessibility, reload/restart and bounded resource use. Obtain authorization before local commands.
3. **Security decision pending:** unattended automation action/trigger/Blueprint access requires an approved principal, explicit scope and revocation model; see [AUTOMATIONS](../docs/AUTOMATIONS.md). No global attention event or own attention sensor.
4. **Later separately authorized work:** complete officially supported HA locales and linguistic validation **before** the prolonged functional pause; reconcile the full stable scope and lab gates. Do not implement on resume alone.
5. **Initial branch promotion:** only after real-HA evidence, independent cold-read audit, permanent knowledge transfer, explicit approval and a final tree excluding `.agent/`. Compatibility activation, main/develop changes and production/release stay separate.

Maintain `.agent/` **during** each authorized execution, at meaningful decisions/tests/blockers, not solely at its end; commit/push checkpoints only when authorized. Never rely on chat history as the source of truth.

## P0 transfer and closure

Use the transfer inventory in Development for all four known temporary files and any later additions. Preserve permanent decisions and evidence, not transcripts or obsolete prototype markup. Independent follow-up must check H-01–H-11 in Validation. Actual removal and final-tree review remain separately authorized pre-promotion work.

## Tooling consolidation and remaining gates

- Completed implementation and static review of platform/runtime preflight,
  step dependencies, bounded diagnostics, regressions and the WSL2 guide.
  The authorized publication of aa29fba is recorded in [PROGRESS](PROGRESS.md).
- Next: owner-run `setup-all`, `self-test` and `full` on the exact reviewed
  SHA in a clean Ubuntu/WSL2 checkout. Review Ruff, Mypy, Core, packaging,
  synthetic fixtures and the first combined coverage baseline.
- Recheck publication state using [HANDOVER](HANDOVER.md). Obtain separate
  explicit approval for each future commit and destination before any push.
- Pending separate work: real laboratory E2E, actual interrupted-execution
  recovery, final continuity transfer and review of the minimum Python,
  exact Core constraints and declared Home Assistant minimum even outside
  the rolling window. See [Compatibility](../docs/COMPATIBILITY.md).
  No matrix expansion or new coverage gate is approved.

## Final tooling consolidation from f1f68e4

- Retain the owner's WSL2 recovery, self-test and partial full-run evidence.
- Address TOOL-001 through TOOL-006 and DOC-001 in one local candidate.
- After publication approval, verify setup reuse in the existing checkout,
  then run self-test and full. Do not reinstall system libraries or Chromium
  unless the probes report them missing.
- Separately review cold guide recovery, actual interruption recovery, lab
  E2E, coverage gaps, compatibility and final continuity transfer.

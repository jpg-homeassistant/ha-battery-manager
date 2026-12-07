# Research and verification backlog

## Evidence-first verification

Before relying on a material technical fact, state the claim and intended use.
Confirm the exact identifier, signature, contract, availability, ownership,
version and behavior as applicable. This covers components, DOM, CSS and theme
hooks; services, events, callbacks, registries, lifecycle and storage;
security, authorization, privacy, permissions and user context; localization
and accessibility; language, library and tooling contracts; tests, CI,
packaging, releases, Git operations and documentation claims.

For Home Assistant decisions, consult in order:

1. Current official documentation for the intended public or external API.
2. Exact applicable upstream tag and commit, including real import paths and identifiers.
3. Applicable upstream tests, migrations, release notes and official decisions.
4. Authorized validation in the appropriate exact-version laboratory when required.
5. The project's verified evidence and documented compatibility range.

Community examples, memory and AI output can suggest where to look. A
registered element, TypeScript declaration, successful import or screenshot
can establish an observation in a specific context. External support needs
evidence of an applicable public contract.

### Claim statuses

Use these statuses for individual claims. A component or feature can have
different statuses for source, contract, availability and runtime behavior.

| Status | Meaning |
| --- | --- |
| VERIFIED | Identified, applicable evidence supports the specific claim for its intended use. Record type, version, scope and limitations. Static verification leaves runtime acceptance open. |
| DOCUMENTED | An authoritative source describes the claim. Applicability or actual use in this context awaits validation. |
| OBSERVED | Directly seen in source or runtime at a stated revision or environment. An external support contract requires separate evidence. |
| INFERRED | Reasoned from indirect evidence, with assumptions stated. |
| UNVERIFIED | Evidence is missing, insufficient or unexamined. |
| NOT_FOUND | The recorded search did not locate evidence. This establishes only the search outcome. |
| CONTRADICTORY | Applicable sources or observations conflict and require resolution. |
| UNSUPPORTED | Positive evidence establishes incompatibility or places the use outside the applicable support contract. Lack of documentation alone is insufficient. |

Record the exact claim or decision and status, source URL or path with
section/lines and version/tag/commit where available, review method and date,
applicability and limits, risk, alternative, next verification step, and the
owner decision where required. Scale effort to risk. A routine standard-language
operation needs no dedicated evidence record.

### Missing, inaccessible or conflicting evidence

1. State the unverified claim and decide whether the decision depends on it.
2. Search the authoritative documentation and exact source revision.
3. Check applicable tests, changelogs, migrations and documented alternatives.
   If official guidance and code disagree, record the conflict and check the
   version pairing before relying on either.
4. Describe any required experiment, environment and version. Obtain separate
   execution authorization where required.
5. Prefer the simplest suitable supported alternative. If none is established,
   propose a local standards-based option and describe maintenance and
   compatibility trade-offs.
6. Stop the affected decision and request owner approval when uncertainty
   materially affects security, correctness, permissions, essential
   compatibility, approved architecture or scope. Continue independent
   authorized work where safe and correct.
7. Record the open question and its closure condition. Keep inaccessible URLs
   and mark their content UNVERIFIED until reviewed.

Evaluate current availability independently of documentation, and public
support independently of source observations. Reassess previously verified
claims when version or context changes. Record only evidence, source metadata,
test results and approvals that can be traced to their origin.

## Research backlog

Reference projects (inspiration, not audited code): https://github.com/andrew-codechimp/HA-Battery-Notes (catalog, replacement); https://github.com/GGSSDD/ha-battery-states (silence and alerts); https://github.com/maxwroc/battery-state-card (grouping); https://github.com/hexperimental/batteryarsenal (inventory); https://github.com/juju35/ha-battery-monitor and successor ha-system-hub (dashboard); https://github.com/DomoticaFacile/battery_monitor (summary sensors). Verify repository status, license and exact source before reuse. Previously discussed issue patterns are regression hypotheses, not a completed source audit.

The approved domain `device_battery_manager` had no matching component in Core 2026.12.0 and no matching Home Assistant integration in the catalog slug and public code/repository searches on 2026-12-05. Catalog entries are repository names, so this is not a registry-wide guarantee of domain availability. An unrelated Android sample uses a similar repository name, and a separate mobile app uses Device Battery Manager as its product name. Recheck before catalog submission.

Stable Core 2026.12.0 requires Python 3.14.2 and builds with 3.14.10. Frontend 20261125.4 pins Node.js 24.22.3 and provides the locale reference. Marketplace requires root hacs.json and a custom integration manifest. Stable Matter source includes replacement description and quantity when exposed. Recorder provides recorder.get_history. Persistent notifications expose a callback registration helper; verify restart reconciliation when notifications enter scope. See the architecture for custom panel registration, permissions and localization constraints, and the development guide for source links.


For HAUI investigations use the [official source register](HA_UI_COMPLIANCE.md#official-source-register)
and [native component catalog](HA_UI_COMPONENTS.md). Add tagged findings
there with supported-contract and runtime status. Treat unapproved
component reuse as an investigation topic.

# ADR 0013 — External panel translations

Accepted on 2026-12-06. The owner authorized English and Spanish in the new
architecture and reserved the full Home Assistant language set for a later increment.

Core 2026.12.0 implements authenticated `frontend/get_translations` with
`language`, a string `category`, optional `integration` (one or more names)
and optional `config_flow`. It returns flattened keys in `resources`, has no
admin decorator and uses the Core integration translation cache and English
fallback. Core discovers custom integrations when named explicitly.
The Frontend 20261125.4 type includes `config_panel`; KNX uses it. The public
integration translation documentation does not establish that category and
command as a stable custom-panel localization contract.

We use local static JSON files under
`custom_components/device_battery_manager/www/locales/`, served by the same
Home Assistant HTTP registration as the script. The custom panel uses the
individual frontend locale. It tries the canonical full tag, its base language,
and English after 404 responses. Successful loads and absences share a
document-level cache. Failures can be retried. A new document revalidates the
resource, and an asynchronous stale language cannot replace the current one.
The title in the sidebar uses the server language and the native `common`
category at panel registration. Native flow and backend translation categories
remain separate.

Add a lowercase canonical locale filename, translate all ordinary keys,
preserve placeholders and provide the locale's plural categories with
`count_other` as fallback. JSON values render as text. Use regional `Intl`
formatting and review right-to-left layouts and long text. No external
runtime resources or secondary WebSocket command are required.

The first externalized build measured 57,742 raw and 18,720 gzip bytes,
down from 63,291 and 20,582. Those are initial-build measurements. The final functional checkpoint 667d289 reports 61,798 raw / 19,720 gzip JavaScript and English 4,297 / Spanish 4,805 raw JSON bytes, with one JSON needed for either exact locale. Full official locale coverage remains a later objective.

## Authorization provenance

Decision recorded on 2026-12-06 in project documentation and historical branch checkpoints. The owner-reported approval is retrospective; no independently verifiable approval artifact is available here. Implementation commits and CI establish implementation/evidence, not independent authorization. Approval is limited to the decision and scope described above; new scope requires separate approval.

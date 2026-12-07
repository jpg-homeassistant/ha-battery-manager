# Research and verification backlog

Reference projects (inspiration, not audited code): https://github.com/andrew-codechimp/HA-Battery-Notes (catalog, replacement); https://github.com/GGSSDD/ha-battery-states (silence and alerts); https://github.com/maxwroc/battery-state-card (grouping); https://github.com/hexperimental/batteryarsenal (inventory); https://github.com/juju35/ha-battery-monitor and successor ha-system-hub (dashboard); https://github.com/DomoticaFacile/battery_monitor (summary sensors). Verify repository status, license and exact source before reuse. Previously discussed issue patterns are regression hypotheses, not a completed source audit.

The approved domain `device_battery_manager` had no matching component in Core 2026.12.0 and no matching Home Assistant integration in the catalog slug and public code/repository searches on 2026-12-05. Catalog entries are repository names, so this is not a registry-wide guarantee of domain availability. An unrelated Android sample uses a similar repository name, and a separate mobile app uses Device Battery Manager as its product name. Recheck before catalog submission.

Stable Core 2026.12.0 requires Python 3.14.2 and builds with 3.14.10. Frontend 20261125.4 pins Node.js 24.22.3 and provides the locale reference. Marketplace requires root hacs.json and a custom integration manifest. Stable Matter source includes replacement description and quantity when exposed. Recorder provides recorder.get_history. Persistent notifications expose a callback registration helper; verify restart reconciliation when notifications enter scope. See the architecture for custom panel registration, permissions and localization constraints, and the development guide for source links.


For HAUI investigations use the [official source register](HA_UI_COMPLIANCE.md#official-source-register)
and [native component catalog](HA_UI_COMPONENTS.md). Add tagged findings
there with supported-contract and runtime status. Treat unapproved
component reuse as an investigation topic.

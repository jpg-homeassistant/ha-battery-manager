# Project status

Functional evidence baseline: [a1d8b06bb4ac916925987c35f0a90eb325884a59](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59), [CI run 47663567427](https://github.com/jpg-homeassistant/ha-battery-manager/actions/runs/47663567427), 2026-12-06. Inspect Git HEAD before work.

| Area | State |
| --- | --- |
| UI setup, discovery, assignments, live inventory | Implemented; Core fixture and unit evidence |
| Panel search, grouping, sorting, filters, personal card/table preferences, information links | Implemented; automated build and reported synthetic Chromium evidence; final lab acceptance pending |
| Battery icon fill | Corrected SVG namespace issue; reported synthetic checks at 0/10/12/50/90/99/100 and mixed binary/percent; real frontend check pending |
| Frontend budget | Offline catalog baseline 63,291 raw / 20,582 gzip; candidate 61,787 raw / 19,719 gzip; 3,213 raw bytes of margin |
| Offline catalog and manual type/quantity | Implemented; exact upstream provenance, isolated Core/Chromium evidence streams and separate real lab gate |
| Manual inclusion/monitoring mappings and notifications | Planned; not implemented |
| Compatibility | Prepared, not activated; exact 2026.10.4 fixture pending; declared minimum 2026.12.0 unchanged; technical floor unknown |
| Marketplace and release | Not listed; no stable release claimed |

GitHub run at the baseline completed all seven jobs successfully. Implementer reported 36 quality tests and 9 Core tests; synthetic Chromium checks are reported, not independent real-HA evidence. Owner has reviewed earlier panel builds in isolated Rancher Desktop. Latest panel acceptance, actual device/permission/lifecycle evidence as required by [Testing](TESTING.md), themes, assistive technology, browser/system back, HA OS and full stable localization remain distinct gates. See [Validation](VALIDATION.md).

At baseline main and develop were foundation-only at f11d674d63ccaa071ee34323a820a29c2ff148e1. No compatibility schedule, required-check change or release is authorized. Four README indicators remain deferred; see [Compatibility](COMPATIBILITY.md).

The focused independent review concluded APTO DOCUMENTALMENTE on 738abd4 with no documentary blockers. Final transfer and inspection after authorized removal of `.agent/` still remain. See [Validation](VALIDATION.md#independent-documentation-audit--2026-12-06).

Next: validate the localization and lab candidate in CI, then run the [lab and observation procedure](VALIDATION.md#stabilization-and-experimental-validation) after owner authorization. Experimental production installation is a separate owner decision. The pre-catalog baseline measured 59,938 bytes raw and 19,586 bytes gzip. Keep the compatibility workflow, installation floor and README indicators unchanged.


The offline catalog is bundled from Battery Notes and the proposed central update remains inactive. Repository rules, distribution minimum, compatibility activation and production use remain separately authorized gates.

The owner confirmed grouping retention and full-row detail activation in the isolated lab for the offline catalog baseline. The owner reopened UX-001 for switch alignment. The candidate measures actual column positions in synthetic Chromium, with owner acceptance pending. The authenticated inventory action fails closed for anonymous automation contexts.

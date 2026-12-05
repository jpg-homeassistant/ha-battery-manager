# Handover

Branch: feature/initial-integration. Last verified preparation commit: 8a287d67eda8d98d092ad08ffea932c23d993916. Permanent branch baseline: f11d674d63ccaa071ee34323a820a29c2ff148e1. Read the actual feature head and associated CI runs before resuming.

Current task: finish verification of the backend increment. The owner authorized pytest-homeassistant 2026.12.0 in GitHub Actions only. Verify Config Flow, event tracking and resource cleanup against the actual in-memory fixtures. Local checkout, Docker and real Home Assistant operations require permission.

Next increment: implement the permission-filtered snapshot/subscription API and contextual settings, using a versioned Store when settings are added. Register the panel at entry setup and resolve its shared title against the server language. Keep panel content per-user localized. Request approval for new frontend build dependencies before use. Preserve existing Rulesets, permanent branches and attribution.

# Handover

Branch: feature/initial-integration. Permanent-branch baseline: f11d674d63ccaa071ee34323a820a29c2ff148e1. Previous checkpoint: 704b836e219dcace95248b862b62190ff2c4fc51. Current checkpoint is the technical preparation commit and any immediately following validation fixes. Inspect the branch tip and Actions jobs for precise commit and final CI evidence.

Current task: owner review of technical preparation, approved identity, initial design and pending security decisions. Read AGENTS.md, PLAN.md and PROGRESS.md, inspect the branch and permanent tips, and do not overwrite existing work.

Next action after review: confirm the sidebar title fallback and authorized tooling, then implement the typed config entry and native discovery slice in PLAN.md. The stable public sidebar API lacks per-user titles. Keep the current Rulesets until explicit owner authorization. Validate the read-only policy tool with an owner account, and require successful CI from the exact synthetic merge tree before any separately authorized promotion.

Authorization remains required for changes of scope/architecture, new dependencies, local commands/tests, software/environment changes, container operations, actual HA changes, destructive actions, administration, merging and publication. Keep the tracking files on the temporary branch until authorized final PR preparation.

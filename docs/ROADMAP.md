# Roadmap

The first-panel consolidation at `22e2acb92a9946ab6797f97d025c6b6d328d9d2e` passed automated checks. The current gate is the owner's manual visual and functional review in isolated Home Assistant Container under Rancher Desktop. Feature work remains frozen.

1. Complete and obtain approval of the current panel review.
2. Identify battery type and quantity using the licensed offline catalog and manual corrections.
3. Add manual devices, explicit additional source mappings and per-device presentation preferences.
4. Add configurable native notifications for low, critical, degradation and replacement conditions.
5. Complete integrated validation and prepare the first stable version, targeting 0.1.0.

Each increment requires separate authorization. See the [product specification](SPECIFICATION.md) for stable requirements and deferred functionality. Required real-installation evidence, mandatory CI and explicit approvals still apply to promotion and publication.

See [Home Assistant compatibility and maintenance](COMPATIBILITY.md) for the rolling support window, Core checks and controlled production hotfix process.

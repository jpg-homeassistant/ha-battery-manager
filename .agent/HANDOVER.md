# Handover

Branch: feature/initial-integration. Prior approved backend checkpoint: 0e4cd4c52445746b42547f8d90b24cc5822dfb2c. Permanent branch baseline: f11d674d63ccaa071ee34323a820a29c2ff148e1. Check the actual branch tip and CI before resuming.

Current checkpoint: incremental registry tracking, partial telemetry completeness, permission-filtered paginated snapshot/subscription commands, administrator-only versioned source assignments, and a packaged TypeScript/Lit panel. The stable public sidebar API supports a shared title resolved on setup/reload. Automatic title refresh waits for browser lifecycle evidence. Owner approved these three npm tools and matching pytest-homeassistant fixtures in GitHub Actions only.

Next: validate the shipped package on an isolated authorized HA instance and exercise responsive layout, dialogs, keyboard and screen-reader access, role-filtered views and subscriptions, and language/title behavior. Local commands, Docker operations and HA instance changes require authorization. Do not remove .agent files, change Rulesets, promote branches, merge or publish before the applicable gates and owner authorization.

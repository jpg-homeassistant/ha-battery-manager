# Development

Permanent main and develop, protected after bootstrap. Temporary feature/fix/refactor/docs/test/perf/chore branches from develop, issue number where available. One responsibility per PR, Conventional Commits PR title, squash into develop and delete; develop linear history. Same-repo develop or explicitly authorized hotfix/* into main via merge commit, no squash/rebase; sync/* propagates production corrections to develop. Adoption conditions are in Compatibility. No direct pushes, force push, deletion, admin bypass; require CI, resolved conversations, up-to-date branch where compatible, owner approval. No routine main backmerge; reconcile exceptional divergence explicitly. Protect tags; SemVer stable from main, prereleases from develop after first merge. Before initial merge use branch build artifacts or local install, not public release tags. No automatic release without approval.

The Rulesets enforce target-specific merge methods. See [repository policy](GITHUB_POLICY.md) for the promotion procedure, workflow integrity controls and limitations. Draft PRs may retain .agent; final ready PRs must remove it.

Run `python scripts/dev.py setup` then `python scripts/dev.py ci` at the repository root with authorization. Windows can use `py -3.14 scripts/dev.py setup` and `py -3.14 scripts/dev.py ci`; on WSL2, native Linux and macOS use the matching `python3.14` if `python` is unavailable. Use Python 3.14.10 as recorded in .python-version. A compatible 3.14 patch at or above 3.14.2 can run local tooling. Recreate an older disposable virtual environment with explicit approval. The CLI uses the platform-specific interpreter in .venv and runs the same doctor, lint, typing and pytest checks as CI. Ruff and Mypy target 3.14; pytest treats deprecation warnings as failures, including pending deprecations. Any future upstream warning exception must be narrowly scoped and documented.

Reference: [Core 2026.12.0](https://github.com/home-assistant/core/releases/tag/2026.12.0), its [Python minimum](https://github.com/home-assistant/core/blob/2026.12.0/pyproject.toml), [builder](https://github.com/home-assistant/core/blob/2026.12.0/.github/workflows/builder.yml), [production Python base](https://github.com/home-assistant/docker-base/blob/2026.10.3/python/3.14/Dockerfile), [constraints](https://github.com/home-assistant/core/blob/2026.12.0/homeassistant/package_constraints.txt), [test pins](https://github.com/home-assistant/core/blob/2026.12.0/requirements_test.txt) and [Ruff pin](https://github.com/home-assistant/core/blob/2026.12.0/.pre-commit-config.yaml). The existing four direct tools match those pins. Pip resolves transitive dependencies; the separate Core fixture suite is implemented in ha_tests and runs in CI. Frontend [20261125.4](https://github.com/home-assistant/frontend/tree/20261125.4) pins [Node.js 24.22.3](https://github.com/home-assistant/frontend/blob/20261125.4/.nvmrc). The TypeScript/Lit/Vite build is implemented; use frontend/package.json and its lockfile for dependencies and CI for the pinned environment. New dependencies require approval. CI currently checks the hosted Windows, macOS and Linux Python environments; WSL2 and Docker smoke checks require separate evidence.

Upstream alignment: consult https://developers.home-assistant.io/ and https://contributors.home-assistant.io/ (quality scale, style, checks, deprecations, Marketplace), https://github.com/home-assistant/core and https://github.com/home-assistant/frontend at stable tags, developer blog and release notes. Verify public APIs and deprecation windows, track own warnings separately from upstream. Use stable mandatory, beta anticipatory and nightly experimental; consolidate workflows (ci, compatibility, marketplace, catalog, release) as implemented. Evaluate Prek/pre-commit, pylint-home-assistant, Hassfest and Marketplace validation, not blindly copy Core infrastructure. No external runtime catalog downloads.

## Container development

Docker is recommended, not a runtime dependency of Device Battery Manager. On Linux prefer Docker Engine with Compose plugin; on Windows/macOS consider Docker Desktop or Rancher Desktop with Moby/dockerd and Compose. Follow current official installation instructions for the developer's OS and architecture:

- https://docs.docker.com/engine/install/
- https://docs.docker.com/desktop/
- https://docs.rancherdesktop.io/getting-started/installation/
- https://www.home-assistant.io/installation/

Ask permission before checking or installing software. Check `docker version` (client and server), `docker compose version`, and `docker context show`; confirm the context is an isolated local test engine, not production. Do not silently change contexts or grant privileged access. If Docker is missing, offer installation guidance and ask whether the developer wants to proceed. Explain platform prerequisites and licensing where applicable.

Use the [isolated validation procedure](VALIDATION.md) for the pinned Compose service, temporary test accounts, synthetic fixtures, evidence and cleanup. HA OS installation remains a separate validation.

See [Home Assistant compatibility and maintenance](COMPATIBILITY.md) for the rolling support window, Core checks and controlled production hotfix process.

## Documentation continuity

For each change inspect affected permanent documents and ADRs, reconcile existing statements, check links, scope, contracts and evidence. Cold-read the result without conversation history and report findings and unresolved discrepancies. Significant changes require cross-document review. Use [Status](STATUS.md), [Traceability](TRACEABILITY.md) and [ADRs](adr/README.md) as navigation, not duplicate requirements.

Before a ready PR, transfer lasting decisions, limitations, regression cases and evidence from .agent into permanent docs/tests, reconcile roadmap and changelog, and verify the resulting tree excludes .agent after separately authorized removal. The PR checklist is the documentation continuity gate; it does not replace existing checks or introduce a workflow. Before initial merge a separate reviewer without conversation context must demonstrate comprehension of scope, architecture, security, next steps, validation and authorization. Resolve findings before promotion.

## Execution and cost boundaries

Before handing off a candidate, run its relevant static checks with the
already available pinned tooling when the checks are authorized and can
run cheaply without preparing an environment. Record the results or the
missing prerequisites. This does not grant permission to install tools,
run suites, trigger CI or use other resources.

Preparation must be idempotent and safe to resume. Verify tool and
dependency compatibility before reusing an installation, complete missing
steps without repeating successful work, and keep administrative actions
explicit. Validation and doctor must never install dependencies implicitly.
See [Validation tooling](VALIDATION_TOOLING.md) for the canonical checks
and their limits.


The owner rejected Codex cloud validation, including Docker probes, cloud HA, additional cloud resources and purchases (recorded in the 2026-12-06 validation-cost checkpoint). Use owner-authorized isolated local HA, separate from production, for real validation. GitHub Actions is the approved build and Core fixture environment: historical approvals covered pytest-homeassistant 2026.12.0 and Vite 8.3.8, TypeScript 6.0.3 and Lit 3.3.3 with locked dependencies. Historical synthetic browser/prevalidation work is not standing permission to install or run tools in a new workspace. Batch checks, reuse exact applicable evidence and retain mandatory gates. Ask before local execution, new dependencies, extra resources, purchases, production access or changed execution scope. No automatic catalog or compatibility activation, release, merge or protection changes without separate approval. These restrictions survive removal of temporary records.

Authorization records must distinguish standing restrictions from task-specific approvals, completed/expired scope and new decisions. Record date, scope, exclusions and durable evidence when available; an implementation commit proves implementation, not independent owner approval. Do not publish private conversations. A generic resume grants no new authority.

## Transfer inventory before promotion

Review PLAN (active scope and pending gates), HANDOVER (current state, blockers and authorization), PROGRESS (historical decisions, evidence and restrictions), and battery-prototype.html (historical visual proposal). Transfer durable requirements and accepted design into Specification/Architecture/ADRs and relevant tests; retain essential SHA/result/procedure evidence in Validation. Historical superseded instructions and fictional prototype markup may be discarded only after verifying their lasting design decisions are represented. Check every additional temporary file if present. Record disposition and unresolved items before separately authorized removal; inspect the actual final tree and obtain independent cold review. Do not remove .agent now.

Portable setup, commands and controlled execution are documented in [Validation tooling](VALIDATION_TOOLING.md).

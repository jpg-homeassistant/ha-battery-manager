# Repository policy

The [policy snapshot](../.github/repository-policy.json) describes the desired repository settings and the three repository Rulesets. Main is deliberately recorded with the proposed loose check. At this checkpoint the deployed main policy is still strict. Develop remains strict and linear with squash merges. Main uses merge commits from same-repository develop; the product branch prepares an additional explicitly authorized hotfix/* route and sync/* propagation. Permanent branches retain foundation routing until authorized adoption. The tag Ruleset protects updates and deletion of v* tags. The required successful job is quality-gate from GitHub Actions (app 15368).

The snapshot is a proposal, not effective configuration or permission to apply it. Inspect live GitHub rules before operations. At the independently audited checkpoint both permanent branches required zero approving reviews; explicit owner authorization is a manual gate, not enforced by that review count. See [Validation](VALIDATION.md) for the dated audit evidence. No policy change is implied.

## Promote develop to main

After the first merge commit, the new main merge commit is absent from develop even when its tree matches the last promoted develop tree. Requiring develop to contain that commit before every subsequent merge conflicts with the regular promotion procedure. With merge commits, main keeps both its past history and all promoted develop commits. Relaxing the latest-base requirement on main allows the next promotion without a routine backmerge. Exceptional divergence requires explicit reconciliation.

GitHub creates a synthetic PR merge commit. The pull_request jobs check out that commit and branch-policy checks its two parents against the event's base and head. GitHub prefers check results on the synthetic commit when they exist. Under loose checks it can fall back to head checks if the synthetic commit lacks them. The workflow publishes a distinct foundation-gate check on pushes to reduce that risk after adoption. It cannot retroactively rename old check runs or guarantee GitHub will require a newly generated synthetic result after every base change.

Serialize promotions under owner control. Keep auto-merge disabled, accept one promotion PR at a time, and stop if main or develop moves during review. Before a separately authorized merge, obtain the current base, head and GitHub potential merge SHA, and verify a successful quality-gate in the designated workflow's pull_request run on that exact synthetic SHA. Verify both parents and the source repository and branch. An absent, skipped, neutral, failed or cancelled check fails this owner gate. A change to either tip invalidates that evidence. Reopen or otherwise trigger a fresh PR run when needed and recheck. An authorized merge should guard the head SHA using `gh pr merge --merge --match-head-commit SHA`; the option does not guard the base SHA. This is a serialized owner procedure with a residual base race, not an atomic technical lock. A main merge queue would be the option to evaluate if concurrent promotion becomes a requirement. It requires merge_group CI and a separately reviewed administrative change.

Use read-only GitHub CLI checks from the repository root with an authenticated owner account. Replace NUMBER and MERGE_SHA with values from the reviewed PR.

```sh
gh pr view NUMBER --repo jpg-homeassistant/ha-battery-manager --json baseRefName,baseRefOid,headRefName,headRefOid,headRepository,isCrossRepository,isDraft,mergeStateStatus
gh api repos/jpg-homeassistant/ha-battery-manager/git/ref/pull/NUMBER/merge --jq .object.sha
gh api repos/jpg-homeassistant/ha-battery-manager/git/commits/MERGE_SHA --jq '[.parents[].sha]'
gh api repos/jpg-homeassistant/ha-battery-manager/commits/MERGE_SHA/check-runs --jq '.check_runs[] | select(.name == "quality-gate") | {app: .app.id, status, conclusion, details_url}'
```

If GitHub does not expose the PR ref through REST, use the GraphQL PR field:

```sh
gh api graphql -F number=NUMBER -f query='query($number:Int!) { repository(owner:"jpg-homeassistant",name:"ha-battery-manager") { pullRequest(number:$number) { baseRefOid headRefOid potentialMergeCommit { oid parents(first:2) { nodes { oid } } } } } }'
```

Require parent order base then head, Actions app 15368, a completed success and the expected pull_request run at the details URL. Inspect the merge result again if the ref or PR metadata changed.

Sources: [ruleset checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), [test-merge versus head checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks), [pull_request event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request), [merge head guard](https://cli.github.com/manual/gh_pr_merge), [merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue).

## Workflow integrity

Pull request workflows and validation scripts run from the proposed merge tree. A proposed change to a workflow, a script, dependencies or validation configuration can alter what passes. A required check bound to the Actions app binds the reporter, not an immutable workflow definition. A skipped GitHub job can be treated as successful by GitHub; the real aggregator always runs and explicitly rejects any non-success dependency, and the owner must verify the aggregator's actual success and origin. This repository currently relies on owner review for changes to that definition and for the source-branch check.

Review .github/workflows, scripts, tests, tool configuration, dependency pins, packaging and repository policy whenever any changes are proposed. Review the exact base-to-merge-tree diff before merging. Treat duplicate checks with the same name as a blocker. If independent reviewers are available, consider verified CODEOWNERS and enforced approval for these paths, including CODEOWNERS itself. A PR author cannot provide the required independent approval. An organization-level required workflow from a separately protected source provides stronger enforcement where the organization plan and permissions expose it. The repository is public and organization-owned, but the availability of that organization rule and independent reviewers has not been confirmed. No new privileged workflow is introduced.

The workflow uses full upstream SHA pins, contents: read, no persisted checkout credentials, no injected secrets, no path-based skip and a merge-tree check for .agent on ready PRs. When packaging exists, build from the integration directory and validate the final artifact excludes .agent. Keep Dependabot targeting develop for update proposals. The current temporary-branch policy rejects dependabot/*; review the update and recreate an approved equivalent change on a same-repository chore/* branch. Keep the existing branch restriction pending authorization for any bot exception.

Sources: [secure use of Actions](https://docs.github.com/en/actions/reference/security/secure-use), [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners), [organization required workflows](https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), [status semantics](https://docs.github.com/en/pull-requests/reference/status-checks).

## Check and apply repository policy

Prerequisites: Python 3.14 and GitHub CLI authenticated to github.com with access to repository settings and Ruleset bypass lists. Write mode requires repository Administration write permission and separate owner authorization. Run the following in a trusted checkout at the repository root after reviewing the script and policy snapshot. No Python packages are needed.

```sh
gh auth status --hostname github.com
python scripts/github_policy.py
```

Verification reads repository settings, includes inherited Rulesets and locates the three repository Rulesets by exact name and scope. It exits 1 on drift or unexpected responses and prints current/expected values. Before applying the proposal, the expected diff is exactly one boolean in main, from true to false. Any other difference requires review. GitHub can omit bypass actors if the caller lacks permissions; missing visibility blocks the script. Already active effective branch rules can additionally be inspected with:

```sh
gh api repos/jpg-homeassistant/ha-battery-manager/rules/branches/main
gh api repos/jpg-homeassistant/ha-battery-manager/rules/branches/develop
```

After the revised CI has been reviewed and adopted on the protected branches, and only after explicit authorization, apply and verify:

```sh
python scripts/github_policy.py --apply main-loose
python scripts/github_policy.py
```

The script verifies the baseline, re-reads main before its only possible PUT, compares the full managed fields after the write, and leaves other Rulesets and settings alone. Repeating an already applied operation causes no write. Additional/inherited Rulesets, unexpected rules and missing bypass visibility stop the application. This is intentionally a verifier plus one narrowly scoped migration, with no create/delete or blanket reconciliation. GitHub's update API has no documented conditional compare-and-swap for this write; avoid concurrent administrative changes. If a timeout occurs after submitting a write, verify before retrying.

Authorized rollback uses `python scripts/github_policy.py --apply main-strict`. The subsequent default verification will again report the expected proposed difference (strict true versus desired false). Use the read-only verification and both effective-rule outputs for evidence and redact private identifiers if applicable. These commands do not merge any PR.

Source: [GitHub REST Rulesets API](https://docs.github.com/en/rest/repos/rules).

See Compatibility for the prepared hotfix and synchronization procedures; the normal promotion procedure above applies to develop. Effective rules and activation remain unchanged. See [Home Assistant compatibility and maintenance](COMPATIBILITY.md) for the rolling support window, Core checks and controlled production hotfix process.

The owner approved full CI on PRs into main/develop and pushes to those permanent branches. Ordinary temporary-branch pushes do not start Foundation CI. The PR synthetic-tree, .agent removal and aggregate required checks are preserved. Chromium runs on the one frontend Linux job. CI summaries contain only compact evidence; screenshots and credentials are not uploaded. No alternate CI provider was validated.

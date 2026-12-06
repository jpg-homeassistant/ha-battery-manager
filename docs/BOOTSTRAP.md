# Bootstrap GitHub — historical reference only

Historical setup procedure for a new repository only. This repository is already initialized; do not repeat these commands. See [Status](STATUS.md) and [repository policy](GITHUB_POLICY.md) for current state.

Create an empty GitHub repository (no README/license initialization). Extract ZIP, open terminal in repository root, and run (replace URL with your actual repository URL):

```sh
git init -b main
git add .
git commit -m "chore: initialize project foundation"
git remote add origin https://github.com/OWNER/ha-battery-manager.git
git push -u origin main
git switch -c develop
git push -u origin develop
```

Initial bootstrap is the only direct-push exception before protections exist. Set default branch develop if desired; main remains stable. Configure rulesets for main/develop: PR required, quality-gate required after first CI run, no force push/deletion, resolved conversations, no bypass, protect workflow changes and tags. Enable squash and merge commit, disable rebase; enforce target-specific merge method via available rulesets or owner procedure. Verify GitHub plan supports required protections; do not claim enabled until checked. Enable private vulnerability reporting. Keep workflow action references pinned to verified full-length commit SHAs. See [repository policy](GITHUB_POLICY.md) for active settings, safe verification and Dependabot handling.

Then create the first temporary branch:

```sh
git switch develop
git switch -c feature/initial-integration
git push -u origin feature/initial-integration
```

Agent creates .agent records on that branch before implementation. Open draft PR to develop when useful. Do not merge until real installation, functionality, CI and owner approval. No public release yet. The original ZIP did not include GitHub rulesets, remote or history. This statement describes that historical archive, not the initialized repository.

With user permission, run `python scripts/dev.py setup` then `python scripts/dev.py ci` from root; return complete sanitized output if checks fail. See the development guide for the verified Core and Python baseline.

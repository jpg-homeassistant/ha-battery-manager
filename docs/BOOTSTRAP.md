# Bootstrap GitHub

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

Initial bootstrap is the only direct-push exception before protections exist. Set default branch develop if desired; main remains stable. Configure rulesets for main/develop: PR required, quality-gate required after first CI run, no force push/deletion, resolved conversations, no bypass, protect workflow changes and tags. Enable squash and merge commit, disable rebase; enforce target-specific merge method via available rulesets or owner procedure. Verify GitHub plan supports required protections; do not claim enabled until checked. Enable private vulnerability reporting. Replace action version tags with verified commit SHAs before production; current foundation uses major tags, not immutable pins. Dependabot PR branch names may need an explicitly approved policy adjustment or manual recreation as chore branches; do not bypass branch policy.

Then create the first temporary branch:

```sh
git switch develop
git switch -c feature/initial-integration
git push -u origin feature/initial-integration
```

Agent creates .agent records on that branch before implementation. Open draft PR to develop when useful. Do not merge until real installation, functionality, CI and owner approval. No public release yet. No actual GitHub rulesets, remote or history included in ZIP.

With user permission, run `python scripts/dev.py setup` then `python scripts/dev.py ci` from root; return complete sanitized output if checks fail. Foundation tool versions are provisional; validate compatibility before extending to HA runtime.

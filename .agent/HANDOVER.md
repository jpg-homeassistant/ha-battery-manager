# Active handover — local validation consolidation

Published and clean starting point: 0e726c46bcc54d28af5a0af237b2641863dd5894
on feature/initial-integration. The owner confirmed Windows self-test and a
partial full run. Native Core startup failed on fcntl. Ubuntu/WSL2 prerequisites
are prepared; project setup and full Linux validation have yet to run.

Authorized: development tooling, reports, regressions, docs, static inspection
and one local commit. No execution of tests/builds/packages, installations, CI,
push, workflow changes or product edits. No operation is in flight.
Current action: fix platform checks, step dependencies and evidence reporting.
After the local review, await publication approval.

Implementation and static review complete. The unpublished local commit
can be identified with git rev-parse HEAD; it descends directly from the
published SHA above. Await explicit publication approval. In the approved
Ubuntu/WSL2 validation copy, check exact SHA and native runtime, then run
setup-all, self-test and full in order. Collect summary.md first; inspect
errors.md and coverage-summary.json only as indicated. Laboratory E2E,
coverage baseline, interruption recovery and final continuity transfer
remain separate.

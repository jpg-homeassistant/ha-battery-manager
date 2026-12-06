# Active handover — validation infrastructure

Base a21f68a3b4d6d7096076c46682556e2097ae8da3, CI 47678757844 successful;
permanent heads verified unchanged. P0 documentary cold recovery is closed;
actual interrupted execution recovery and final continuity transfer remain open.

Authorized scope: portable validation, reports, measured coverage and browser
harness preparation. No product edits, agent-run validation, installations,
GitHub dispatch, or publication without separate approval. Playwright dependency
and CI event policy were presented for approval. Continue portable implementation
independently. Read the current plan and Validation tooling documentation.

Current candidate: shared dev runner, report provenance and coverage,
tracked packaging, self-assessed Core quality rules, Chromium fixtures,
read-only laboratory path, and approved CI event policy are implemented
locally. Next: programmer runs setup, the negative browser control and
one full validation in this candidate worktree. Share only summary.md
first. Coverage, package, browser, Core and lab results are not established
for this candidate. No push or final publication is authorized.

The recovery push of 7b672ce was confirmed. A focused local correction
requires separate fast-forward approval before publication. Obtain the exact
new SHA in a fresh directory outside the laboratory, then have the programmer
run the negative browser control and one full validation. E2E is separate.

Latest human evidence: a7381a2 Windows setup passed. The first negative run
was blocked by malformed JUnit; ordinary suites, coverage and E2E remain open.
After specific fast-forward approval, update the existing validation copy in
place, preserve compatible environments, run self-test and then full. Ask for
the compact UTF-8 summary first. Compatibility minimum and constraints review
is pending without any matrix or workflow change.

# N4 independent review (reviewer: separate subagent, different model from the implementers)

Round 1 verdict: changes
- DW1 DW2 DW3 DW4 DW5 DW7 DW8 pass; DW6 fail.
- Must-fix: BSD sed in tests (macOS CI); single-writer rule contradicted itself
  (agent-README, roles.md); README stated Karpathy's post as the project's origin
  without support; wrong link/overstated description for Dfintz/Fintz-harness-kit;
  EXAMPLES used Write(...) deny rule that does not match; likely shellcheck findings.
- Nice-to-have: single-loop node row, SAW normalization, before.png at red step,
  missing violation-count line, .env rule depth, Korean wording, reader issues
  (T-id in usage example, checker location, requirements line, tracked .agent/).

Round 2 verdict: approve
- All items re-checked; tests 19/19; check.sh on this repo's record exits 0.
- Still unverified locally: shellcheck and macOS (first real run is CI).

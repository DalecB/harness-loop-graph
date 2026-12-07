### N1 · attempt 1
changed: wrote tests/run.sh before check.sh existed
EXPECTED: all cases fail (no checker)
SAW: 0 passed, 19 failed
evidence: evidence/T-001/n1-tests-red.log

### N1 · attempt 2
changed: wrote scripts/check.sh (bash 3.2 + POSIX awk)
EXPECTED: 19 passed
SAW: 19 passed, 0 failed
evidence: evidence/T-001/n1-tests-green.log

### N4 · attempt 1
changed: independent review of N1-N3
EXPECTED: approve
SAW: changes (DW6 fail, 6 must-fix)
evidence: evidence/T-001/n4-review.md

### N4 · attempt 2
changed: orchestrator applied all review items; re-review
EXPECTED: approve
SAW: approve
evidence: evidence/T-001/n4-tests-after-fixes.log

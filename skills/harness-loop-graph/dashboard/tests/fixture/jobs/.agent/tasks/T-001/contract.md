# T-001 · checkout-v2 coupon report (jobs)
goal: Write a nightly CSV of coupon use
inputs: request in PROGRESS.md
output: PR on feat/checkout-v2
constraints: do not touch migrations/ outside N2
assumptions: codes are case-insensitive (D-0003)
done_when:
- [DW1] `pytest tests/test_report.py` exits 0
undo_tier: T3
unverified:
- [R1] report runtime on production volume · how: first nightly run · status: open
- [R2] finance share permissions · how: finance opens the file · status: accepted A-0003

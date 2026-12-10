# Approvals

## A-0001 · T-001 · status: pending
Request: run migration 0042 (coupons table) on the production DB
Recommend: approve. Adds one table, no lock (dry run: evidence/T-001/n2-a3.log)
Alternative: wait for the Friday deploy window
Undo: 0042_down (dry run verified)
Nodes: N4
Continuing meanwhile: N3
Unverified: R1

## A-0002 · T-001 · status: approved
Request: add the coupons table to the shared staging DB
Recommend: approve. Staging only
Undo: drop table
Nodes: N2

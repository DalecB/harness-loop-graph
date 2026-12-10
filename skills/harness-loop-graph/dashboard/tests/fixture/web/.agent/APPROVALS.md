# Approvals

## A-0001 · T-001 · status: pending
Request: run migration 0042 (coupons table) on the production DB
Recommend: approve. Adds one table, no lock (dry run: evidence/T-001/n2-a3.log)
Alternative: wait for the Friday deploy window
Undo: 0042_down (dry run verified)
Nodes: N4
Continuing meanwhile: N3
Unverified: R1

## A-0003 · T-001 · status: blocked
Request: decide the copy for the expired-coupon message
Recommend: "This coupon has expired"
Nodes: N3
Tried: two drafts rejected by the reviewer (runs.md N3)

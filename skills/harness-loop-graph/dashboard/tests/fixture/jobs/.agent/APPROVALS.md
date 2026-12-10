# Approvals

## A-0001 · T-001 · status: pending
Request: schedule the nightly coupon report on the production cron
Recommend: approve. Read-only query, 40s on a staging copy
Undo: remove the cron entry
Nodes: N2

## A-0002 · T-001 · status: rejected
Request: email the report to finance every night
Recommend: reject. Finance pulls it from the share instead
Nodes: N2

## A-0003 · T-001 · status: approved
Request: close T-001 with R2 (finance share permissions) unverified
Recommend: approve. Finance confirms on first use

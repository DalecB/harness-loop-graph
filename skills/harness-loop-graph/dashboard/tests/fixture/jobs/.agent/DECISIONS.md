# Decisions

## D-0001 · 2026-12-01 · T-000 · T2
Decision: install the harness with the default gate policy
Options: A) default policy  B) stricter deny list
Why: defaults cover the danger zones found by the scout
Decided by: agent + reviewer approve
Undo: delete .agent/ and the settings merge

## D-0002 · 2026-12-06 · T-001 · T2
Decision: export the coupon report as CSV, not XLSX
Options: A) CSV  B) XLSX
Why: finance imports CSV; no new dependency
Decided by: agent + reviewer approve
Undo: switch the writer

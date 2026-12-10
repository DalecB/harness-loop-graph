# Decisions

## D-0001 · 2026-12-01 · T-000 · T2
Decision: install the harness with the default gate policy
Options: A) default policy  B) stricter deny list
Why: defaults cover the danger zones found by the scout
Decided by: agent + reviewer approve
Undo: delete .agent/ and the settings merge

## D-0002 · 2026-12-03 · T-001/N2 · T2
Decision: validate coupons in the order service, not the gateway
Options: A) gateway middleware  B) order service  C) new coupon service
Why: B keeps pricing rules in one place; C is out of scope
Evidence: evidence/T-001/n2-a3.log
Decided by: agent(implementer) + reviewer approve
Undo: revert the N2 commit

## D-0003 · 2026-12-04 · T-001 · T1
Decision: treat coupon codes as case-insensitive
Options: A) exact match  B) case-insensitive
Why: support tickets show users typing lower case
Decided by: agent(implementer)
Undo: revert one line

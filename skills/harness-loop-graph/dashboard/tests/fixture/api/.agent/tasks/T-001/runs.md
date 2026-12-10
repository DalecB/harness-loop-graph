### N1 · attempt 1
changed: wrote coupon.spec.ts
EXPECTED: red
SAW: red: 3 failing
evidence: evidence/T-001/n1-a1.log

### N2 · attempt 1
changed: check in gateway
EXPECTED: unit 12 green
SAW: unit 9 green, 3 red (gateway has no cart)
evidence: evidence/T-001/n2-a1.log

### N2 · attempt 2
changed: move check to order service
EXPECTED: unit 12 green
SAW: unit 11 green, 1 red (case)
evidence: evidence/T-001/n2-a2.log

### N2 · attempt 3
changed: lower-case codes (D-0003)
EXPECTED: unit 12 green
SAW: unit 12 green
evidence: evidence/T-001/n2-a3.log

### N3 · review 1
VERDICT: changes
note: missing test for expired coupons

### N3 · review 2
VERDICT: approve
note: expired case covered; evidence/T-001/n3-review.md


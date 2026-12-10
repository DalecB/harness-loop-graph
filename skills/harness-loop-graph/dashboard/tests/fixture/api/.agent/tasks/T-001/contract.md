# T-001 · checkout-v2 coupon API (api)
goal: Accept a coupon code at checkout and apply the discount
inputs: request in PROGRESS.md
output: PR on feat/checkout-v2
constraints: do not touch migrations/ outside N2
assumptions: codes are case-insensitive (D-0003)
done_when:
- [DW1] `npm test -- coupon.spec.ts` exits 0
- [DW2] `npm run lint` exits 0
undo_tier: T3
unverified:
- [R1] migration 0042 on production-size data · how: staging restore · status: open
- [R2] payment provider sandbox rejects stacked discounts · how: sandbox call · status: open
- [R3] rate limit on coupon lookups · how: load test · status: verified (2026-12-08)

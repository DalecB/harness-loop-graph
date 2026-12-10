# T-001 · checkout-v2 coupon field (web)
goal: Show a coupon field on the checkout page
inputs: request in PROGRESS.md
output: PR on feat/checkout-v2
constraints: do not touch migrations/ outside N2
assumptions: codes are case-insensitive (D-0003)
done_when:
- [DW1] `npm test -- CouponField` exits 0
- [DW2] after.png shows the discounted total
undo_tier: T2
unverified:
- [R1] Safari autofill on the coupon field · how: real device · status: open
- [R2] copy for the expired-coupon message · how: A-0003 · status: open

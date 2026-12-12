# RTGS settlement engine: journal and settlement rules (vendor document, rev 3.2)

All integers are little endian.

## Journal file
    magic "RTGJ" | u16 version | u16 bank_count | u32 business_day (yyyymmdd)
    bank_count x { char[8] code | i64 opening_balance_krw }
    u8 currency_count
    currency_count x { char[3] code | u8 minor_exponent | u64 rate_e4 }
    records until end of file: u8 type | u8 length | payload[length]

Banks and currencies are referred to by their index in these tables.
`rate_e4` is the day's fixing: won per one major unit, multiplied by 10^4.

    type 1 PAY     u32 seq | u32 t_ms | u8 sender | u8 receiver | u8 currency | u8 priority | u64 amount_minor | u16 operator
    type 2 AMEND   u32 seq | u32 t_ms | u32 ref_seq | u8 currency | u64 amount_minor | u16 operator
    type 3 CANCEL  u32 seq | u32 t_ms | u32 ref_seq | u16 operator
    type 4 CUTOFF  u32 seq | u32 t_ms

Records are processed in file order.

## Value of an instruction
Settlement is in won. For an amount in minor units of a currency with exponent
e and fixing rate_e4:

    value_krw = round_half_even( amount_minor * rate_e4 / (10^e * 10^4) )

## Settlement
Each bank has a balance (never negative) and a queue of its outgoing payments.
The queue is ordered by priority, highest first, then by seq, lowest first.
Only the head of a queue is ever tried.

`release(b)`: keep a first-in first-out work list, starting with b alone.
Take the bank x at the front off the list. While x's queue is not empty and
x's balance is at least the value of the head payment: remove the head, debit
x, credit the receiver, and put the receiver at the back of the work list
unless it is on the list at that moment. Repeat until the work list is empty.

- PAY: compute the value, insert the payment into the sender's queue,
  then `release(sender)`.
- AMEND: if the referenced payment is still queued, replace its currency and
  amount, recompute its value, keep its place in the queue, then
  `release(sender)`. Otherwise the record has no effect.
- CANCEL: if the referenced payment is still queued, remove it, then
  `release(sender)`. Otherwise the record has no effect.
- CUTOFF: every payment still queued is rejected. Nothing moves.

The end-of-day position of a bank is its balance after CUTOFF.

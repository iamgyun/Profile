107_Patience  (Misc / remote service)

Connect:
  nc <HOST> <PORT>        (organizers will post the address)

On connect the service gives you:
  session_seed=<32 hex chars>     a fresh 16-byte seed, per connection
  pow_bits=<N>                    proof-of-work difficulty
  pow_prefix=<24 hex chars>       a fresh PoW challenge, issued before EVERY guess

To make one UNLOCK attempt you must send a line:
  <nonce> <pin>
where:
  - <nonce> is any string such that sha256(pow_prefix + nonce) has pow_bits
    leading zero BITS, and
  - <pin> is the 6-digit unlock code.

A correct pin returns:  OK LISATHON{...}
A wrong pin returns:     DENIED wrong pin   (and a brand-new pow_prefix)

The unlock code is NOT meant to be guessed. It is derived deterministically from
the per-session seed:

  pin = ( int.from_bytes( sha256( bytes.fromhex(seed) + b"ADAPT-UNLOCK-v1" ), "big" ) % 1000000 )
  # zero-padded to 6 digits

So: read the seed, compute the pin, solve ONE proof-of-work, submit once.

The live banner will suggest brute-forcing all 1,000,000 PINs. Count the cost: a
fresh proof-of-work is required before every single guess. Patience — and a
little arithmetic — beats brute force here.

Flag format: LISATHON{...}

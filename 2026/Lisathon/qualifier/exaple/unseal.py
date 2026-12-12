#!/usr/bin/env python3
"""Opens flag.sealed with your answer string.  usage: python3 unseal.py '<answer>'
A wrong answer prints nothing useful: there is no partial credit and no hint."""
import hashlib, hmac, sys, pathlib

def _ks(key, n):
    out = b""; i = 0
    while len(out) < n:
        out += hashlib.sha256(key + i.to_bytes(4, "big")).digest(); i += 1
    return out[:n]

blob = (pathlib.Path(__file__).parent / "flag.sealed").read_bytes()
answer = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read().strip()
salt, tag, ct = blob[5:21], blob[21:53], blob[53:]
k = hashlib.pbkdf2_hmac("sha256", answer.encode(), salt, 200_000, 64)
if hmac.compare_digest(tag, hmac.new(k[32:], ct, "sha256").digest()):
    print(bytes(a ^ b for a, b in zip(ct, _ks(k[:32], len(ct)))).decode())
else:
    print("no")

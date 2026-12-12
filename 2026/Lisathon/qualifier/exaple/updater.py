#!/usr/bin/env python3
"""OTA updater verifier (player handout).

Usage: python3 updater.py pub.pem sample.ota
The real updater executes the payload in a sandbox; this tool only verifies and
prints the parsed container.
"""
import hashlib
import struct
import sys

from cryptography.hazmat.primitives import serialization

MAGIC = b"OTA1"
DIGEST_INFO_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def parse(blob):
    assert blob[:4] == MAGIC, "bad magic"
    i = 4
    n = struct.unpack(">H", blob[i:i + 2])[0]; i += 2
    name = blob[i:i + n]; i += n
    n = struct.unpack(">I", blob[i:i + 4])[0]; i += 4
    payload = blob[i:i + n]; i += n
    n = struct.unpack(">H", blob[i:i + 2])[0]; i += 2
    sig = blob[i:i + n]
    return name, payload, sig, blob[:i - 2 - n]


def verify(pub, signed, sig):
    k = (pub.key_size + 7) // 8
    em = pow(int.from_bytes(sig, "big"), pub.public_numbers().e,
             pub.public_numbers().n).to_bytes(k, "big")
    digestinfo = DIGEST_INFO_PREFIX + hashlib.sha256(signed).digest()
    # Lax parser: 00 01, any number of FF, 00, then DigestInfo. Trailing bytes
    # after the DigestInfo are not checked.
    if em[:2] != b"\x00\x01":
        return False, "bad prefix"
    i = 2
    while i < len(em) and em[i] == 0xFF:
        i += 1
    if i >= len(em) or em[i] != 0:
        return False, "missing 00 separator"
    if em[i + 1:i + 1 + len(digestinfo)] != digestinfo:
        return False, "digest mismatch"
    return True, "valid"


def main():
    pub = serialization.load_pem_public_key(open(sys.argv[1], "rb").read())
    blob = open(sys.argv[2], "rb").read()
    name, payload, sig, signed = parse(blob)
    ok, msg = verify(pub, signed, sig)
    print("filename:", name.decode(errors="replace"))
    print("payload :", payload.decode(errors="replace"))
    print("verify  :", msg)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

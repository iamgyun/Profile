# OTA container format

```
magic       4 bytes   "OTA1"
name_len    u16 BE
name        name_len bytes
data_len    u32 BE
data        data_len bytes
sig_len     u16 BE
sig         sig_len bytes
```

The signature covers every byte before `sig_len`, i.e.
`magic || name_len || name || data_len || data`.

## Verification (as implemented in updater.py)

* RSA, 2048-bit, **e = 3**.
* `em = sig^3 mod n`, rendered as 256 big-endian bytes.
* The parser checks:
  1. `em` starts with `00 01`;
  2. skip any run of `FF` bytes;
  3. require a `00` separator;
  4. require the next 51 bytes to equal
     `3031300d060960864801650304020105000420 || SHA256(signed)`.
* Bytes after the DigestInfo are ignored.

The runner executes `data` as a shell command in the head-unit sandbox. A valid
update whose data is `cat /flag` returns the flag.

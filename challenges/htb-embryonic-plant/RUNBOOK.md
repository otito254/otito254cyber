# Embryonic Plant :  RUNBOOK.md
## Operational Guide

### Challenge Overview
- **Challenge:** Embryonic Plant (Easy, 4.8★, 260 XP)
- **Category:** Cryptography
- **Flag:** `HTB{baae20bc00ee226553b3af3efccb724d}`
- **Zip password:** `hackthebox`
- **Files:** `crypto_embryonic_plant/server.py` (1078 bytes)

### Target
No host to exploit :  the challenge prints its parameters over the challenge service.
Retrieve them with:

```bash
nc 154.57.164.71 41402
```

Output is three lines: `n`, `s = [...]`, `enc_flag = ...`.

### Cipher Description
The server builds an RSA-style key and a leaking LCG, then encrypts the flag with AES:

```python
self.r = getPrime(768)
self.p, self.q = getPrime(768), getPrime(768)
while self.p < self.r and self.q < self.r:   # p, q are forced BELOW r
    self.p, self.q = getPrime(768), getPrime(768)
self.n = self.p * self.q * self.r
phi = (self.p - 1) * (self.q - 1) * (self.r - 1)
self.d = inverse(self.e, phi)               # e = 0x10001

def next(self):
    self.s = (self.s * self.p + self.q) % self.r
    return self.s
```

- `seed` = `getPrime(512)` (secret), `r` = 768-bit prime, `p`, `q` = 768-bit primes **both < r**
- `n = p*q*r` is published (2303 bits)
- Five LCG outputs `s1..s5` are published; `s0` (the seed) is **not**
- `key = sha256(long_to_bytes(d))`, `enc_flag = AES-256-ECB(key, pad(flag))`

### Attack Strategy
The private exponent `d` is recoverable **without factoring `n`**, because the LCG leaks
`p`, `q`, and `r` directly.

1. **Recover `r`.** The recurrence is linear, so its first differences satisfy
   `Δ_i = s_i − s_{i−1} = p·Δ_{i−1} (mod r)`, i.e. `Δ_i = p^i·Δ_1 (mod r)`.
   Therefore `r` divides every quantity `Δ_i² − Δ_{i+1}·Δ_{i−1}`.
   Take two of them and gcd :  that yields `r` (768 bits) even though each value is ~1536 bits.

2. **Recover `p`, `q`.** Both are `< r`, so a residue modulo `r` is the exact number:
   - `p ≡ Δ_2 · Δ_1⁻¹ (mod r)`
   - `q ≡ s_3 − p·s_2 (mod r)`
   Verify with `p*q*r == n`.

3. **Recover `d` and decrypt.** `phi = (p−1)(q−1)(r−1)`, `d = e⁻¹ mod phi`,
   `key = sha256(long_to_bytes(d))` :  note this hashes the **integer** `d`,
   not `phi` or `n`. AES-256-ECB decrypt and strip PKCS#7.

### Reproduction Steps
```bash
# 1. Get parameters
nc 154.57.164.71 41402 > out.txt

# 2. Solve (Python 3 + pycryptodome)
python3 solve.py out.txt
# -> HTB{baae20bc00ee226553b3af3efccb724d}
```

### Prerequisites
- `python3`, `pycryptodome` (`pip install pycryptodome`)
- Network reachability to `154.57.164.71:41402`

### Verification
- `p*q*r == n` must hold exactly (confirms all three primes are correct)
- `(E*d) % phi == 1` must hold
- Decrypted plaintext must carry valid PKCS#7 padding and start with `HTB{`
- Re-run against a fresh `nc` session :  identical flag (static instance)

### Pitfalls
- **Do not factor `n`.** It is 2303 bits with three 768-bit primes; it is infeasible.
  The LCG is the weakness :  it leaks the factors instead.
- **`long_to_bytes(d)`**, not `long_to_bytes(n)` or `phi`. The key is derived from `d`.
- ECB mode means no IV; just decrypt the full ciphertext and unpad.
- The seed `s0` is never needed :  `q` is recoverable from any three consecutive outputs.

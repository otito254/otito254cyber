# Embryonic Plant :  EXECUTIVE_REPORT.md
## Management Summary

### Outcome
**Challenge solved.** The flag was recovered without factoring the RSA modulus.

- **Flag:** `HTB{baae20bc00ee226553b3af3efccb724d}`
- **Category:** Cryptography (Easy, 260 XP)
- **Result:** Full key recovery; AES-256-ECB decryption of the captured ciphertext.

### What Was Happening
The challenge pretended to be a standard RSA key-exchange: a 2303-bit modulus `n = p*q*r`
and a 768-bit prime `r` that was supposed to be secret. In practice the same generator
also ran a linear congruential generator whose outputs were printed alongside `n`.

That generator was the leak. Its recurrence `s_i = p·s_{i−1} + q (mod r)` is linear, and
linear recurrences have a well-known property: the *second difference* of the output
sequence reveals the modulus `r`. Once `r` is known, the two hidden primes `p` and `q`
fall out arithmetically, because the code enforces `p, q < r` :  a number reduced modulo
`r` is the number itself.

With `p`, `q`, `r` known, the private exponent `d` is a single modular inverse, and the
AES key is a plain hash of `d`. The ciphertext decrypted cleanly.

### Risk / Impact
For a CTF this is a scoring win. In a real system the pattern matters more than the flag:

- **Publishing generator output alongside public parameters** turns a "hard" key into a
  trivial derivation. Any PRNG whose state can be observed from public values must not be
  relied on for secrecy.
- **Reusing one prime as both an RSA factor and an LCG modulus** creates a cross-domain
  leak: a weakness in the low-level generator undoes the high-level scheme.
- **Hiding a prime with a size constraint** (`p, q < r`) is not a security measure :  it
  is an invitation, because it makes the modulus recoverable by a short computation.

### Remediation (if this design were production)
1. Never expose generator states or internal outputs; derive keys from a CSPRNG seeded
   with a secret, and never print intermediate values.
2. Do not reuse a prime across primitives. If `r` is an RSA factor, it must not also be an
   LCG modulus.
3. Use a vetted crypto library (RSA/OAEP, AEAD) rather than hand-assembled key schedules.
4. Treat "the secret is the private exponent" as the only secret; everything derived from
   public data must be computable by an attacker.

### Verification Performed
- Recovered `p`, `q`, `r` and confirmed `p*q*r == n` exactly.
- Confirmed `e*d ≡ 1 (mod phi)`.
- Decrypted ciphertext with valid PKCS#7 padding, plaintext begins `HTB{`.
- Reproduced the identical flag from two independent connections to the service.

### Status
Closed. Flag captured and documented in `WRITEUP.md` / `POC.md`.

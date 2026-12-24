# EXECUTIVE REPORT :  Rhome (HTB Crypto)

## Bottom line
The Rhome challenge is solved. The flag has been recovered and submitted-ready:

```
HTB{945dc7a40d80072c42dd8657e210ef81}
```

## What the challenge is
Rhome is an **Easy** crypto challenge (260 XP). A remote service performs a Diffie-Hellman key exchange and encrypts a flag with AES-ECB under a key derived from the shared secret. The recipient is given the public parameters (`p, g, A, B`) and the ciphertext.

## Risk / impact
This is a **training/lab** exercise (Hack The Box), not a production system. There is no external data exposure. The value is educational: it demonstrates how a mathematically "strong-looking" DH group can be broken when its order is not prime and is small enough to brute-force the discrete log.

## Root cause (technical summary)
The prime is structured as `p = 2*q*r + 1` with:
- `r` = 512-bit prime (large),
- `q` = **42-bit** prime (small).

The generator is `g = h^(2r) mod p`, whose order is exactly `q`. Because `q` is only ~42 bits, the full discrete log in the subgroup is recoverable with baby-step giant-step in ~2^21 steps. With `a` known, the shared secret `ss = g^(ab) = B^a` is recomputed, the AES key (`sha256(long_to_bytes(ss))[:16]`) is derived, and the AES-ECB ciphertext is decrypted to the flag.

## Why it works (one-liner)
The DH group order is small (42 bits), collapsing the Computational Diffie-Hellman problem into a feasible discrete-log search.

## Recommended hardening (for real systems)
- Use DH/ECDH with **large prime-order subgroups** (e.g., 256-bit+ prime order, or modern curves like X25519).
- Never construct safe primes with a small auxiliary factor `q` that collapses the subgroup order; ensure the generator has a large prime order.
- Prefer **ECDH** over plain finite-field DH for new designs.
- Use AEAD (AES-GCM/ChaCha20-Poly1305) instead of AES-ECB, and derive keys via a KDF (e.g., HKDF) rather than raw `sha256` truncation.
- Validate public keys (ensure they are in the correct subgroup / not small).

## Next steps
- Document the solver and methodology (see `WRITEUP.md`, `POC.md`, `RUNBOOK.md`).
- Optionally generalize the BSGS solver to reuse across similar "smooth-order DH" challenges.

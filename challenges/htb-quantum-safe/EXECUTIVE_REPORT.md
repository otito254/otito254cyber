# Quantum-Safe :  EXECUTIVE_REPORT.md
# HTB Crypto Challenge (Easy)

## Challenge
Quantum-Safe :  a "post-quantum"/lattice-style encryption of a flag.

## Summary
The challenge encrypts each flag character as `o = v·M + r` using a fixed public matrix `M` and a **reused small noise vector `r`** (3 components, 0–10) across every character. Because `r` is constant and tiny, the scheme is trivially breakable by exhaustive search over its 1,331 possible values, with validity checked via matrix inversion and ASCII/range constraints.

## Finding
- Root cause: nonce/reuse :  the same `r` is used for all 47 ciphertext rows instead of being sampled per character.
- Recovered `r = (7, 3, 0)`.
- Flag: `HTB{r3duc1nG_tH3_l4tTicE_l1kE_n0b0dY's_pr0bl3M}`.

## Risk / Lesson
Reusing a small secret vector across many encryptions with a known public transform destroys security: an attacker can enumerate the noise space and validate candidates against structural constraints (integrality, printable plaintext, bounded padding). A quantum-safe scheme must sample fresh randomness per encryption and never reuse a masking vector.

## Recommendation
Use a fresh, large random mask per message (proper LWE-style encryption), not a short constant vector. Do not rely on matrix obscurity for confidentiality.

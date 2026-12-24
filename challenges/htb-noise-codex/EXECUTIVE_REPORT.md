# Noise Codex :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: Noise Codex
- **Difficulty:** Easy (4.4★, 260 XP)
- **Category:** Cryptography
- **Status:** SOLVED
- **Flag:** `HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}`

### Executive Summary
The Noise Codex challenge implements a custom "Affine Noise Cipher" that encrypts each plaintext bit as `c = anchor * d + 2*e + b`, where `anchor` is a secret 1024-bit prime, `d` is a large random distortion, `e` is entropy noise, and `b` is the plaintext bit. The noise term `2*e + b` is bounded by `2^514`, which is small relative to the 1024-bit anchor.

### Vulnerability
All ciphertext values are close multiples of the same secret prime `anchor`:
- `c_i = anchor * d_i + r_i` where `r_i < 2^514`
- This is an instance of the **Approximate Common Divisor (ACD)** problem

By constructing a lattice from the ciphertext values and applying LLL lattice reduction, we recover a short vector that reveals `d_0`, from which `anchor = round(c_0 / d_0)` is computed directly. Once `anchor` is known, each plaintext bit is recovered as `b_i = (c_i mod anchor) mod 2`.

### Impact
- Complete recovery of the encrypted flag
- The cipher provides no semantic security: the shared anchor across all ciphertext values enables lattice-based key recovery
- With 328 ciphertext samples, the ACD problem is solvable in seconds using standard lattice reduction

### Remediation
- Do not reuse the same modulus/anchor across multiple ciphertexts
- Use proper padding (e.g., OAEP) to prevent structure in ciphertext
- Ensure noise magnitude is comparable to the modulus, not exponentially smaller

# Executive Report :  RSAisEasy

## Summary
A cryptographic challenge ("RSAisEasy") was solved by exploiting a common RSA key-generation flaw: two moduli sharing a prime factor. The challenge published `n1`, two ciphertexts `c1`, `c2`, and a masked value `(n1·E)+n2` where `E` is random. The shared prime `q` between `n1 = p·q` and `n2 = q·z` was recovered via a GCD, fully breaking both RSA keys and revealing the flag.

## Impact
- **Severity:** Critical (full confidentiality break of both encrypted flags).
- **Root cause:** Reuse of a prime factor across two RSA moduli ("common factor" / shared-prime attack). Even with the second modulus masked by multiplication with a random `E`, the shared factor leaks through a GCD with the masked value.
- **Affected data:** Both `flag1` and `flag2` plaintexts.

## Method (high level)
1. Compute `q = gcd(n1, (n1·E)+n2)`, which equals `gcd(n1, n2)`.
2. Derive `p = n1/q` and `n2 = (n1·E+n2) mod n1`; then `z = n2/q`.
3. Reconstruct private exponents and decrypt both ciphertexts.
4. Concatenate the two plaintext fragments into the final flag.

## Result
Flag recovered: `HTB{1_m1ght_h4v3_m3ss3d_uP_jU$t_4_l1ttle_b1t?}`

## Recommendations
- Never reuse prime factors across RSA moduli; generate each key independently with a CSPRNG.
- Treat any value derived from secret moduli (even masked/obfuscated) as sensitive; here the mask `E` did not prevent factor recovery.
- Use distinct, independently generated keys and validate no shared factors exist (e.g., batch GCD checks across a key corpus).
- Prefer modern, well-vetted key generation (e.g., `getPrime` per modulus, as intended) and rotate any keys suspected of sharing factors.
EOF
echo done
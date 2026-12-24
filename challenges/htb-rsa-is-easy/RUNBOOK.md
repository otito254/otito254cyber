# RUNBOOK :  RSAisEasy (HTB Crypto)

## Environment
- OS: Parrot Security 7.x
- Tools: Python 3, pycryptodome (`Crypto.Util.number`), standard library `math.gcd`
- Evidence: `/home/scop/Downloads/a12c734a-6ff7-4e31-8204-6d990803d383.zip` (password `hackthebox`)

## Steps
1. Extract the challenge archive:
   ```bash
   unzip -P hackthebox a12c734a-6ff7-4e31-8204-6d990803d383.zip -d /tmp/rsaeasy
   ```
   Files: `RSAisEasy.py`, `output.txt`.

2. Read `RSAisEasy.py` :  note it generates `p, q, z` primes, `n1 = p*q`, `n2 = q*z`, encrypts two flags with `e = 0x10001`, and prints `n1, c1, c2, (n1*E)+n2` where `E` is 69 random bytes. The shared prime `q` between `n1` and `n2` is the weakness.

3. Recover `q` without `n2` by exploiting the shared factor:
   - `gcd(n1, (n1*E)+n2) = gcd(n1, n2) = q`, because `n1*E` is a multiple of `n1`.
   - Then `p = n1 // q`.

4. Recover `n2`: since `n2 < n1` in practice here, `n2 = (n1*E+n2) % n1` (the remainder is divisible by `q`, confirming it). Then `z = n2 // q`.

5. Decrypt:
   - `phi1 = (p-1)*(q-1)`; `d1 = e^-1 mod phi1`; `m1 = c1^d1 mod n1`.
   - `phi2 = (q-1)*(z-1)`; `d2 = e^-1 mod phi2`; `m2 = c2^d2 mod n2`.
   - Convert both with `long_to_bytes`.

6. Concatenate `m1` and `m2` to form the full flag.

## Verification
- `p*q == n1` and `q*z == n2` both hold.
- Decrypted plaintexts are ASCII and join into a valid `HTB{...}` flag.
- Flag: `HTB{1_m1ght_h4v3_m3ss3d_uP_jU$t_4_l1ttle_b1t?}`

## Solver
See `POC.md` / accompanying script.
EOF
echo done
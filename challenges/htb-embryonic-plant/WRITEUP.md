# Embryonic Plant :  WRITEUP.md
## Technical Deep-Dive

### 1. Problem
The challenge ships a Python RSA-style construction and prints its public material plus
five outputs of a custom generator:

```
n = <2303-bit integer>
s = [s1, s2, s3, s4, s5]
enc_flag = <96 hex chars>
```

The goal is the plaintext of `enc_flag`, AES-256-ECB under
`key = sha256(long_to_bytes(d))` where `d` is the RSA private exponent.

### 2. The Construction
```python
class RNG:
    def __init__(self, seed):
        self.e = 0x10001
        self.s = seed                     # getPrime(512), secret
        self.r = getPrime(768)
        while True:
            self.p, self.q = getPrime(768), getPrime(768)
            if self.p < self.r and self.q < self.r:
                break
        self.n = self.p * self.q * self.r
        phi = (self.p - 1) * (self.q - 1) * (self.r - 1)
        self.d = inverse(self.e, phi)

    def next(self):
        self.s = (self.s * self.p + self.q) % self.r
        return self.s
```

Three facts matter:

1. `n = p·q·r` with `p`, `q`, `r` all 768-bit primes :  factoring `n` is out of reach.
2. The LCG modulus is **`r`**, the same prime that is a factor of `n`.
3. The code forces `p < r` and `q < r`.

Fact 3 is the door: any value congruent to `p` or `q` modulo `r` **is** `p` or `q`,
because both lie strictly inside one residue range.

### 3. Recovering `r` from the LCG
Let `s_i` be the outputs and define first differences `Δ_i = s_i − s_{i−1}`.

From `s_i ≡ p·s_{i−1} + q (mod r)` and `s_{i−1} ≡ p·s_{i−2} + q (mod r)`, subtracting
cancels `q`:

```
Δ_i = s_i − s_{i−1} ≡ p·(s_{i−1} − s_{i−2}) = p·Δ_{i−1}  (mod r)
```

By induction `Δ_i ≡ p^i·Δ_1 (mod r)`. Now form a determinant-like quantity:

```
Δ_i² − Δ_{i+1}·Δ_{i−1}
  ≡ (p^i·Δ_1)² − (p^{i+1}·Δ_1)(p^{i−1}·Δ_1)
  ≡ p^{2i}·Δ_1² − p^{2i}·Δ_1²
  ≡ 0  (mod r)
```

So `r | Δ_i² − Δ_{i+1}·Δ_{i−1}` for every `i`. Each such expression is ~2r in size
(≈1536 bits) :  too big to factor directly, but their **gcd** collapses to `r`:

```
r = gcd( Δ_2² − Δ_3·Δ_1 ,  Δ_3² − Δ_4·Δ_2 )
```

The two expressions are independent, so the gcd is `r` (up to small cofactors, which are
then removed by intersecting with `n`: `r = gcd(gcd(A,B), n)`). This is the crux :  the
"hard" RSA modulus is bypassed by reading the modulus off a linear recurrence.

### 4. Recovering `p` and `q`
With `r` known:

```
p ≡ Δ_2 · Δ_1⁻¹  (mod r)        # from Δ_2 ≡ p·Δ_1
q ≡ s_3 − p·s_2  (mod r)        # from s_3 ≡ p·s_2 + q
```

Because `0 < p, q < r`, the residues are the exact integers :  no ambiguity, no
branching on wraps. The seed `s_0` is never needed, which is convenient since it is secret.

Sanity gate: recompute `p*q*r` and require equality with the published `n`. This catches
any wrong index or a gcd that returned a proper factor.

### 5. Recovering `d` and decrypting
```
phi = (p−1)(q−1)(r−1)
d   = e⁻¹ mod phi                  # e = 0x10001
key = sha256(long_to_bytes(d))     # note: the INTEGER d, encoded big-endian
ct  = bytes.fromhex(enc_flag)
pt  = AES-256-ECB-decrypt(key, ct) with PKCS#7 unpad
```

`long_to_bytes` matters: `d` is a ~2304-bit integer; its big-endian byte string is the
AES key input. Using `phi` or `n` by mistake produces a plausible-looking but wrong key
and a padding failure.

### 6. Why It Works (one paragraph)
The scheme's security assumed that knowing `n` hides `p`, `q`, `r`. But the same code
used the prime `r` as an LCG modulus and printed LCG outputs. An LCG is linear, so its
outputs satisfy a low-order recurrence whose coefficients and modulus are recoverable
from a handful of terms :  and here the modulus is simultaneously an RSA factor. The
"secret" prime was therefore not secret at all: it was the period/modulus of a published
sequence. Once `r` is known, the size constraint `p, q < r` converts the remaining
unknowns into residues, and the private key falls out in a few modular operations.

### 7. Evidence
- `n` bit length: 2303
- `r` bit length: 768; `p`, `q` bit lengths: 768 each
- `p*q*r == n`: True
- `(e*d) % phi == 1`: True
- Decrypted plaintext: `HTB{baae20bc00ee226553b3af3efccb724d}` with valid PKCS#7 padding
- Reproduced identically from two separate `nc` sessions to `154.57.164.71:41402`

### 8. Alternative Approaches Considered
- **Factoring `n`** (ECM/RSA-2303): infeasible; three 768-bit primes.
- **Brute-forcing the 512-bit seed**: infeasible; and the seed isn't needed.
- **Direct AES key guess**: no.
- **LCG state recovery via lattice/Pollard-Kangaroo**: unnecessary :  the linear
  recurrence is solvable in closed form, and the modulus is directly available from the
  determinant identity.

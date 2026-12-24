# Noise Codex :  WRITEUP.md
## Technical Deep-Dive

### Challenge Details
- **Name:** Noise Codex
- **Difficulty:** Easy (4.4★)
- **XP:** 260
- **Category:** Cryptography
- **Flag:** `HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}`

### Cipher Analysis

#### Source Code
```python
anchor = getPrime(1024)

class AffineNoiseCipher:
    def inscribe_noise(self, message):
        bits = "".join(f"{ord(c):08b}" for c in message)
        ciphertext = []
        for bit in bits:
            b = int(bit)
            distortion = random.randint(self.anchor, self.anchor**2)
            entropy = random.randint(2**256, 2**512)
            c = self.anchor * distortion + 2 * entropy + b
            ciphertext.append(c)
        return ciphertext
```

#### Mathematical Formulation
For each plaintext bit `b_i ∈ {0, 1}`:

```
c_i = anchor * d_i + 2 * e_i + b_i
```

Where:
- `anchor`: 1024-bit prime (shared secret)
- `d_i ∈ [anchor, anchor^2]`: ~1024-2048 bits
- `e_i ∈ [2^256, 2^512]`: 256-512 bits
- `b_i`: plaintext bit

**Key observation:** Since `2 * e_i + b_i < 2^513 < anchor`, the noise is bounded:

```
c_i mod anchor = 2 * e_i + b_i
b_i = (c_i mod anchor) mod 2
```

If `anchor` is known, decryption is trivial: compute `(c_i mod anchor) mod 2` for each ciphertext value.

### Attack: Lattice-Based Approximate Common Divisor

#### Problem Reduction
We have 328 ciphertext values `c_0, ..., c_327`, each satisfying:
- `c_i = anchor * d_i + r_i` where `r_i < 2^514`
- All `c_i` share the same unknown `anchor`

This is the **Approximate Common Divisor (ACD)** problem: find a large integer `anchor` that approximately divides many integers.

#### Lattice Construction
We build an `m × m` integer matrix using `c_0` as a pivot:

```
Row i (0 ≤ i < m-1):  c_0 at position (i, i), zeros elsewhere
Row (m-1):             c_1, c_2, ..., c_{m-1}, 1
```

A lattice vector with coefficients `a_0, ..., a_{m-1}` is:

```
v = (a_0*c_0 + a_{m-1}*c_1, a_1*c_0 + a_{m-1}*c_2, ..., a_{m-2}*c_0 + a_{m-1}*c_{m-1}, a_{m-1})
```

Setting `a_{m-1} = d_0` and `a_i = -floor(d_0 * c_{i+1} / c_0)` gives:

```
v = (d_0 * c_1 mod c_0, d_0 * c_2 mod c_0, ..., d_0 * c_{m-1} mod c_0, d_0)
```

For the true `d_0`, each `d_0 * c_i mod c_0 < 2^1538` (derived from the noise bound), making all entries < 2^2046 bits. This vector is exceptionally short compared to lattice basis vectors (~3070 bits per entry).

#### LLL Reduction
Applying LLL lattice reduction (via `fpylll`) to this 20-dimensional lattice recovers a short vector whose last entry is `d_0`. We verify candidates by checking:

```
anchor = round(c_0 / d_0_candidate)
max(c_i mod anchor for all i) < 2^514
```

#### Results
- **Lattice dimension:** 20
- **Recovered `d_0`:** 2046 bits
- **Recovered anchor:** 1024-bit prime
- **Max remainder:** 513 bits (within 2^514 bound)
- **All 328 ciphertext values verified**

### Decryption
Once `anchor` is recovered:

```python
bits = []
for c in ciphertext:
    r = c % anchor
    bits.append(str(r % 2))

flag = ""
for i in range(0, len(bits), 8):
    byte = "".join(bits[i:i+8])
    flag += chr(int(byte, 2))
```

**Result:** `HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}`

### Why Previous Approaches Failed
| Approach | Reason for Failure |
|----------|-------------------|
| GCD of differences | `gcd(c_i - c_j)` yields small values; noise terms prevent anchor recovery |
| Simple parity `c mod 2` | `c_i mod 2 = (d_i + b_i) mod 2`; `d_i mod 2` is random, masking `b_i` |
| Continued fractions of `c_i/c_j` | Error `~2^-2557` too large for Legendre's theorem (`1/(2q^2) ~ 2^-4097`) |
| Lattice (this approach) | **Succeeds** :  directly targets the ACD structure |

### Files
- `source.py` :  Challenge cipher implementation
- `output.txt` :  328 ciphertext integers
- `solve11.py` :  Working lattice-based solver
- `RUNBOOK.md` :  Operational guide
- `EXECUTIVE_REPORT.md` :  Management summary
- `POC.md` :  Proof of concept

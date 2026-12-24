# Noise Codex :  RUNBOOK.md
## Operational Guide

### Challenge Overview
- **Challenge:** Noise Codex (Easy, 4.4★, 260 XP)
- **Category:** Cryptography
- **Flag:** `HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}`
- **Zip password:** `hackthebox`

### Cipher Description
The Affine Noise Cipher encrypts each bit of the flag as:

```
c_i = anchor * d_i + 2 * e_i + b_i
```

Where:
- `anchor` :  1024-bit prime (unknown, the secret we must recover)
- `d_i` :  `random.randint(anchor, anchor**2)` (structural distortion)
- `e_i` :  `random.randint(2**256, 2**512)` (entropy noise)
- `b_i` :  plaintext bit (0 or 1)

Since `0 <= 2*e_i + b_i < 2^514 < anchor`, we have:
- `c_i mod anchor = 2*e_i + b_i`
- `b_i = (c_i mod anchor) mod 2`

### Attack Strategy
Recover the 1024-bit prime `anchor` from the ciphertext alone, then decrypt each bit as `(c_i mod anchor) mod 2`.

**Key insight:** `c_i ≈ anchor * d_i` with noise `< 2^514`. All ciphertext values are close to multiples of `anchor`. This is the Approximate Common Divisor (ACD) problem.

**Lattice construction:**
Build an `m × m` integer matrix:
- Row `i` (0..m-2): `c_0` at diagonal position `(i, i)`
- Row `m-1`: `c_1, c_2, ..., c_{m-1}, 1`

The vector `(d_0 * c_1 mod c_0, ..., d_0 * c_{m-1} mod c_0, d_0)` is in this lattice and is exceptionally short (~2046 bits per entry vs 3070+ bits for basis rows). LLL reduction recovers it.

From `d_0`, compute `anchor = round(c_0 / d_0)`, then decrypt:
```
b_i = (c_i mod anchor) mod 2
```

### File Locations
- Challenge source: `/home/scop/Documents/htb-noise-codex/source.py`
- Ciphertext: `/home/scop/Documents/htb-noise-codex/output.txt`
- Working solver: `/home/scop/Documents/htb-noise-codex/solve11.py`
- Working directory: `/home/scop/Documents/htb-noise-codex/`

### Step-by-Step Execution

1. **Extract the challenge zip** (password: `hackthebox`):
   ```bash
   unzip -P hackthebox a289e12a-1cb9-46f5-8a65-d9375c754aff.zip
   ```

2. **Install fpylll** (required for LLL):
   ```bash
   pip install fpylll --break-system-packages
   pip install cysignals --break-system-packages
   ```

3. **Run the solver:**
   ```bash
   cd /home/scop/Documents/htb-noise-codex
   python3 solve11.py
   ```

4. **Verify the flag:**
   ```
   HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}
   ```

### Dependencies
- Python 3.13+
- `fpylll` (LLL lattice reduction)
- `cysignals` (fpylll dependency)

### Notes
- The lattice dimension `m=20` works; using more samples increases robustness but slows reduction.
- The anchor is verified by checking that `c_i mod anchor < 2^514` for all 328 ciphertext values.
- Max remainder after decryption: 513 bits (well within the 2^514 noise bound).

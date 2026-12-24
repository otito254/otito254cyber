# Quantum-Safe :  WRITEUP.md
# HTB Crypto Challenge (Easy) :  Technical Deep-Dive

## Source analysis (`source.sage`)
```
r = vector(ZZ, [randint(0, 10) for _ in range(3)])
FLAG = open('flag.txt').read()
pubkey = Matrix(ZZ, [
    [47, -77, -85],
    [-49, 78, 50],
    [57, -78, 99]
])
for c in FLAG:
    v = vector([ord(c), randint(0, 100), randint(0, 100)])
    f.write(f'{vector([ord(c), randint(0, 100), randint(0, 100)]) * pubkey + r}\n')
```

Note: `r` is computed **once**, outside the loop, and reused for every character. `v[1]` and `v[2]` are fresh random padding (0–100) per row; `v[0]` is the flag byte.

## Math
Each output row is a row-vector equation:
```
o = v·M + r        (o, v, r are 1×3 row vectors; M is 3×3)
```
So
```
v = (o − r)·M⁻¹ = (o − r)·adj(M) / det(M)
```

`det(M) = 6297` (nonzero → invertible).
`adj(M)`:
```
[[11622, 14253, 2780],
 [7701,  9498, 1815],
 [-624,  -723, -107]]
```

## Attack
`r` has 11³ = 1,331 possibilities (each component 0–10). For each candidate `r`:
1. For every output row `o`, compute `num = (o − r)·adj(M)`.
2. Require `num ≡ 0 (mod 6297)` component-wise (so `v` is integral).
3. `v = num / 6297`; require `v[0] ∈ [32,126]` (printable ASCII) and `v[1], v[2] ∈ [0,100]`.
4. A candidate is valid only if **all 47 rows** pass.

## Result
Unique valid candidate:
- `r = (7, 3, 0)`
- Recovered flag: `HTB{r3duc1nG_tH3_l4tTicE_l1kE_n0b0dY's_pr0bl3M}`

## Why it works
The noise vector `r` is far too small (0–10) and is reused across all ciphertexts. With the public matrix known, the noise space is small enough to exhaust, and the printable/range constraints act as a strong oracle that isolates the single correct `r`. This is a nonce-reuse / small-noise failure, not a quantum-resistance property.

## Solver
See `POC.md` / `solve.py`.

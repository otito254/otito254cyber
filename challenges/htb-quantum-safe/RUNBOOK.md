# Quantum-Safe :  RUNBOOK.md
# HTB Crypto Challenge (Easy)

## Objective
Recover the flag from `output.txt` given `source.sage`.

## Files
- `crypto_quantum_safe/source.sage` :  encryption algorithm + public key
- `crypto_quantum_safe/output.txt` :  47 encrypted rows (one per flag char)
- `solve.py` :  brute-force solver

## Encryption (from source.sage)
```
r = vector(ZZ, [randint(0,10) for _ in range(3)])      # fixed, reused for all chars
pubkey = Matrix(ZZ, [[47,-77,-85],[-49,78,50],[57,-78,99]])
for c in FLAG:
    v = vector([ord(c), randint(0,100), randint(0,100)])
    write(v * pubkey + r)                                # one row per char
```

## Key observation
`r` (3 components, each 0–10) is constant across all 47 rows. Only 11³ = 1331 candidates.
Since `pubkey` is invertible (det = 6297), for a candidate `r`:
```
v = (o - r) * pubkey^{-1} = (o - r) * adj(pubkey) / 6297
```
A correct `r` makes every row recover an integer `v` where:
- `v[0] = ord(c)` is printable ASCII (32–126)
- `v[1], v[2]` are in [0, 100]

## Steps
1. Extract zip (password: `hackthebox`).
2. Parse the 47 rows from `output.txt`.
3. Brute-force `r1, r2, r3 ∈ [0,10]`.
4. For each candidate, require all rows to yield integral, in-range `v`.
5. The unique valid `r` yields the flag.

adj(pubkey):
```
[[11622, 14253, 2780],
 [7701,  9498, 1815],
 [-624,  -723, -107]]
```

## Result
- `r = (7, 3, 0)`
- Flag: `HTB{r3duc1nG_tH3_l4tTicE_l1kE_n0b0dY's_pr0bl3M}`
- Unique solution (1 of 1331 candidates validated across all 47 rows).

## Verification
Run `python3 solve.py` :  prints the single solution and flag. All rows integral; `v[1],v[2]` ∈ [0,100]; `v[0]` printable ASCII.

# Quantum-Safe :  POC.md
# Working solver / exploit

## How to run
```
python3 solve.py
```

## `solve.py`
Brute-forces the reused noise vector `r` (components 0–10) and validates each candidate against all 47 ciphertext rows using exact integer arithmetic (no floating point).

## Output
```
num outputs: 47
solutions: 1
r = (7, 3, 0)
FLAG = HTB{r3duc1nG_tH3_l4tTicE_l1kE_n0b0dY's_pr0bl3M}
```

## Proof of correctness
- Exactly 1 of 1,331 `r` candidates passes all constraints.
- Every recovered `v` is integral; `v[0]` is printable ASCII; `v[1], v[2]` ∈ [0,100].
- Concatenating `chr(v[0])` over all rows yields a well-formed HTB flag.

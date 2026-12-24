# Noise Codex :  POC.md
## Proof of Concept

### Flag
`HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}`

### Working Exploit

**File:** `/home/scop/Documents/htb-noise-codex/solve11.py`

```python
from fpylll import IntegerMatrix, LLL

with open("output.txt", "r") as f:
    ciphertext = eval(f.read())

n = len(ciphertext)
c0 = ciphertext[0]
m = 20

# Build lattice: ACD attack on c_i = anchor * d_i + r_i
M = IntegerMatrix(m, m)
for i in range(m - 1):
    M[i, i] = c0
for j in range(m - 1):
    M[m - 1, j] = ciphertext[j + 1]
M[m - 1, m - 1] = 1

LLL.reduction(M)

# Extract anchor from reduced basis
for i in range(m):
    row = [M[i, j] for j in range(m)]
    d0_candidate = abs(row[m - 1])
    if d0_candidate > 0 and 1000 <= d0_candidate.bit_length() <= 2100:
        anchor = c0 // d0_candidate
        for offset in range(-5, 6):
            a_candidate = anchor + offset
            if a_candidate <= 0:
                continue
            # Verify: all remainders must be < 2^514
            if all((c % a_candidate).bit_length() <= 520 for c in ciphertext):
                # Decrypt flag
                bits = []
                for c in ciphertext:
                    bits.append(str((c % a_candidate) % 2))
                flag = "".join(
                    chr(int("".join(bits[i:i+8]), 2))
                    for i in range(0, len(bits), 8)
                    if len(bits[i:i+8]) == 8
                )
                print(f"Flag: {flag}")
                break
```

### Execution
```bash
cd /home/scop/Documents/htb-noise-codex
python3 solve11.py
```

**Output:**
```
n=328, c0 bits: 3070
Built 20x20 lattice

Checking reduced basis vectors...
Row 0: max_entry_bits=2561, last_entry_bits=2046
  *** ANCHOR CANDIDATE at offset 0: 1024 bits ***
  FOUND! Anchor: 164402719672345215073829428735717557756567193421978009297551706902713108670016609570405874271706278725280615925611348168195172295728363418512008345720021892377239594133562822511728463730646210357687537560736691914954360902850522686962670978389935704755300357272786671321093585282806313799135559664510432674677
  Max remainder: 26773105840276743717968332006761479458402792794447883293325040834200470711048819447138054040382801884011534354865207814418640755627151787094178333668147934 (513 bits)
Flag: HTB{LLL_r3c0V3R_7H3_tRu7H_fR0m_7H3_n0153}
```

### Verification
- **Anchor:** 1024-bit prime recovered from lattice reduction
- **Max remainder:** 513 bits (< 2^514 noise bound ✓)
- **All 328 ciphertext values** produce valid remainders
- **Decrypted flag** matches expected `HTB{...}` format

### Required Dependencies
```bash
pip install fpylll --break-system-packages
pip install cysignals --break-system-packages
```

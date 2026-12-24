# Low Logic :  Proof of Concept

**Challenge:** Low Logic  
**Flag:** `HTB{4_G00d_Cm05_3x4mpl3}`  

---

## 1. Purpose

This PoC simulates the logic chip and recovers the flag by processing all 192 input rows through the boolean function `OUT0 = (in0 AND in1) OR (in2 AND in3)`.

## 2. Solver Script (Python)

```python
#!/usr/bin/env python3
"""
Low Logic PoC solver.
Simulates the chip: OUT0 = (in0 AND in1) OR (in2 AND in3)
Packs 192 output bits into 24 bytes to recover the flag.
"""
import csv

CSV_PATH = '/path/to/extracted/hw_lowlogic/input.csv'

def main():
    rows = []
    with open(CSV_PATH) as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            rows.append([int(x) for x in row])

    print(f"[*] Loaded {len(rows)} input rows")

    # Chip function: OUT = (in0 & in1) | (in2 & in3)
    outputs = [(r[0] & r[1]) | (r[2] & r[3]) for r in rows]

    # Pack bits MSB-first, 8 rows per byte
    flag_bytes = bytearray()
    for i in range(0, len(outputs), 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | outputs[i + j]
        flag_bytes.append(byte)

    flag = bytes(flag_bytes).decode('ascii')
    print(f"[+] FLAG: {flag}")

    assert flag == 'HTB{4_G00d_Cm05_3x4mpl3}', f"Unexpected flag: {flag}"

if __name__ == '__main__':
    main()
```

### Expected Output

```
[*] Loaded 192 input rows
[+] FLAG: HTB{4_G00d_Cm05_3x4mpl3}
```

## 3. Verification

- All 192 input rows processed with the function `(in0 & in1) | (in2 & in3)`
- 192 output bits packed into 24 bytes (MSB first)
- Result decodes to valid ASCII: `HTB{4_G00d_Cm05_3x4mpl3}`
- Flag verified against challenge submission

## 4. Notes

- The ZIP password is `hackthebox`
- All 16 unique 4-bit input combinations appear (each 12 times across 192 rows)
- The chip implements `OUT0 = (in0 ∧ in1) ∨ (in2 ∧ in3)` :  a 2-level AND-OR circuit
- Output bits are packed MSB-first; LSB-first packing would produce garbage

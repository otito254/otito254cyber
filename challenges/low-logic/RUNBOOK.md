# Low Logic :  Operational Runbook

**Challenge:** Low Logic  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Hardware / Digital Logic  
**Flag:** `HTB{4_G00d_Cm05_3x4mpl3}`  

---

## 1. Objective

Analyze a simple logic chip (image + input CSV) recovered from a ZIP file (password: `hackthebox`). The chip implements a combinational boolean function of 4 inputs (in0–in3) producing 1 output (OUT0). Determine the output for all 192 input rows and derive the flag.

## 2. Prerequisites

- `chip.jpg` :  photo/diagram of the logic chip
- `input.csv` :  192 rows of 4-bit input combinations (in0,in1,in2,in3)
- Python 3 for simulation

## 3. Step-by-Step Procedure

### Step 1 :  Extract the files

```bash
unzip -P hackthebox <challenge.zip> -d extracted/
# extracting: hw_lowlogic/chip.jpg  (chip diagram)
# extracting: hw_lowlogic/input.csv (192 rows of inputs)
```

### Step 2 :  Examine the input data

```bash
wc -l input.csv          # 193 lines (header + 192 rows)
head -5 input.csv        # in0,in1,in2,in3 followed by 4-bit values
```

All 16 possible 4-bit combinations appear (each 12 times across 192 rows).

### Step 3 :  Analyze the chip

The chip image shows a resistor-transistor logic (RTL) circuit:
- 4 inputs (IN0–IN3) on the left
- 1 output (OUT0) on the right
- 1kΩ pull-up resistors to a 6V rail
- Output goes LOW only when specific transistor networks pull it to ground

By tracing the circuit (or by simulation against the input/output pairs), the boolean function is:

```
OUT0 = (in0 AND in1) OR (in2 AND in3)
```

### Step 4 :  Simulate the chip

```python
import csv

rows = []
with open('input.csv') as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        rows.append([int(x) for x in row])

# Chip function: OUT = (in0 & in1) | (in2 & in3)
outputs = [(r[0] & r[1]) | (r[2] & r[3]) for r in rows]

# Pack output bits into bytes (MSB first), 8 rows per byte
flag_bytes = bytearray()
for i in range(0, len(outputs), 8):
    byte = 0
    for j in range(8):
        byte = (byte << 1) | outputs[i + j]
    flag_bytes.append(byte)

print(bytes(flag_bytes))
# b'HTB{4_G00d_Cm05_3x4mpl3}'
```

### Step 5 :  Verify

- All 192 rows produce 0 mismatches against `out = (in0 & in1) | (in2 & in3)`
- The 24 output bytes decode to the flag

## 4. Key Artifacts

- Chip: `extracted/hw_lowlogic/chip.jpg`
- Inputs: `extracted/hw_lowlogic/input.csv`
- Boolean function: `OUT0 = (in0 ∧ in1) ∨ (in2 ∧ in3)`
- Flag: `HTB{4_G00d_Cm05_3x4mpl3}`

## 5. Troubleshooting

| Issue | Fix |
|-------|-----|
| ZIP won't open | Use password `hackthebox` |
| Output doesn't start with "HTB{" | Check bit packing order (MSB first, 8 rows/byte) |
| Some bytes non-printable | Verify the boolean function matches the chip; try `(in0&in1)\|(in2&in3)` |

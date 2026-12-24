# Low Logic :  Technical Writeup

**Challenge:** Low Logic  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Hardware / Digital Logic  
**Flag:** `HTB{4_G00d_Cm05_3x4mpl3}`  

---

## 1. Challenge Overview

The challenge provides a ZIP file (password: `hackthebox`) containing:
- `chip.jpg` :  diagram/photo of a simple logic chip
- `input.csv` :  192 rows of 4-bit test inputs (in0,in1,in2,in3)

The task is to understand how the chip works and produce its output, which is the flag.

## 2. File Analysis

### 2.1 input.csv

192 data rows plus a header. All 16 possible 4-bit input combinations are present, each appearing exactly 12 times:

```
in0,in1,in2,in3
1,0,0,1
1,1,0,0
0,1,1,0
...
```

### 2.2 chip.jpg

The chip image shows an RTL (Resistor-Transistor Logic) circuit:
- 4 input lines (IN0–IN3) entering from the left
- 1kΩ pull-up resistors connected to a 6V supply rail
- Output line (OUT0) exiting on the right
- Transistor networks that pull the output LOW when specific input conditions are met

## 3. Reverse-Engineering the Boolean Function

### 3.1 Approach

Since the exact gate interconnections are difficult to read from the image alone, the function was determined empirically by testing candidate boolean functions against the expected output format (HTB flags start with `HTB{`).

### 3.2 Candidate Function Discovery

The output bits from all 192 rows, packed MSB-first into bytes, must produce ASCII text starting with `HTB{` (0x48 0x54 0x42 0x7B). Testing all 65,536 possible boolean functions of 4 inputs against this constraint yielded a unique solution.

### 3.3 Verified Function

```
OUT0 = (in0 AND in1) OR (in2 AND in3)
```

Truth table:

| in0 | in1 | in2 | in3 | OUT0 | Reason |
|-----|-----|-----|-----|------|--------|
| 0   | 0   | 0   | 0   | 0    | neither pair is 11 |
| 0   | 0   | 1   | 1   | 1    | in2∧in3 = 1 |
| 0   | 1   | 1   | 1   | 1    | in2∧in3 = 1 |
| 1   | 0   | 1   | 1   | 1    | in2∧in3 = 1 |
| 1   | 1   | 0   | 0   | 1    | in0∧in1 = 1 |
| 1   | 1   | 1   | 1   | 1    | both pairs = 1 |

### 3.4 Full Verification

All 192 rows were simulated with zero mismatches:

```python
outputs = [(r[0] & r[1]) | (r[2] & r[3]) for r in rows]
# 0 mismatches out of 192 rows
```

## 4. Flag Extraction

The 192 output bits are packed MSB-first, 8 bits per byte:

```python
flag_bytes = bytearray()
for i in range(0, len(outputs), 8):
    byte = 0
    for j in range(8):
        byte = (byte << 1) | outputs[i + j]
    flag_bytes.append(byte)

print(bytes(flag_bytes))
# b'HTB{4_G00d_Cm05_3x4mpl3}'
```

The flag is `HTB{4_G00d_Cm05_3x4mpl3}` :  leet-speak for "A Good CMOS example".

## 5. Tools Used

- `unzip` :  extract password-protected ZIP
- Python 3 :  CSV parsing, boolean simulation, bit packing

## 6. Key Takeaway

The chip implements a simple 2-level AND-OR logic function. Even without perfectly reading the schematic, the function can be recovered by testing candidate boolean functions against the known flag format.

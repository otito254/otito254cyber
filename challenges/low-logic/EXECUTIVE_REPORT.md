# Low Logic :  Executive Report

**Challenge:** Low Logic  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Hardware / Digital Logic  
**Flag:** `HTB{4_G00d_Cm05_3x4mpl3}`  
**Status:** Completed :  Flag recovered

---

## 1. Executive Summary

A simple logic chip was analyzed to determine its boolean function. The chip implements a combinational circuit with 4 inputs (in0–in3) and 1 output (OUT0) using resistor-transistor logic (RTL) with 1kΩ pull-up resistors to a 6V rail. By simulating the chip against all 192 input combinations, the output function was determined to be:

```
OUT0 = (in0 AND in1) OR (in2 AND in3)
```

Packing the 192 output bits into bytes (MSB first) yields the flag: `HTB{4_G00d_Cm05_3x4mpl3}`.

## 2. Technical Findings

| Finding | Detail |
|---------|--------|
| **Chip type** | Combinational logic chip (RTL implementation) |
| **Inputs** | 4 bits: in0, in1, in2, in3 |
| **Output** | 1 bit: OUT0 |
| **Pull-up resistors** | 1kΩ to 6V |
| **Boolean function** | `OUT0 = (in0 ∧ in1) ∨ (in2 ∧ in3)` |
| **Input rows** | 192 (all 16 combos, each ×12) |
| **Output bytes** | 24 bytes (192 bits ÷ 8) |
| **Flag** | `HTB{4_G00d_Cm05_3x4mpl3}` |

## 3. Boolean Function Analysis

The output is HIGH (1) when either:
- Both in0 and in1 are HIGH, OR
- Both in2 and in3 are HIGH

Otherwise the output is LOW (0). This is a 2-level AND-OR logic structure implementable with two AND gates feeding an OR gate.

Truth table (representative):

| in0 | in1 | in2 | in3 | OUT0 |
|-----|-----|-----|-----|------|
| 0   | 0   | 0   | 0   | 0    |
| 0   | 0   | 0   | 1   | 0    |
| 0   | 0   | 1   | 1   | 1    |
| 0   | 1   | 0   | 0   | 0    |
| 0   | 1   | 1   | 1   | 1    |
| 1   | 0   | 1   | 1   | 1    |
| 1   | 1   | 0   | 0   | 1    |
| 1   | 1   | 1   | 1   | 1    |

## 4. Flag Derivation

The 192 output bits (one per input row) are packed MSB-first into 24 bytes:

```
HTB{4_G00d_Cm05_3x4mpl3}
```

This is leet-speak for "A Good CMOS example" :  a play on the chip being a CMOS/RTL logic circuit.

## 5. Conclusion

The chip implements a simple `(in0 AND in1) OR (in2 AND in3)` function. Simulating all 192 input rows and packing the output bits recovers the flag: `HTB{4_G00d_Cm05_3x4mpl3}`.

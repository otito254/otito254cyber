# HTB Flagportation :  Runbook

## Challenge Overview
- **Platform**: HackTheBox
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: `154.57.164.64:32141` (TCP socket :  QTT terminal)
- **Flag**: `HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}`

## Prerequisites
- Python 3 with `pwntools` (`pip install pwntools`)
- Understanding of quantum teleportation basics

## Quick Start
```bash
python3 solve.py
```

## Solution Steps

### 1. Connect to Target
```python
from pwn import *
io = remote("154.57.164.64", 32141)
```

### 2. Understand the Protocol
The QTT terminal implements quantum teleportation:
- Server creates Bell pair (q1, q2), then encodes the flag qubit on q0
- Alice (server) measures q0, q1 in Z basis → sends two classical bits (m0, m1)
- You must apply corrections on Bob's qubit (q2): X if m1=1, Z if m0=1
- Then measure q2 in the announced basis (Z or X)
- Decode the 2-bit chunk based on basis and measurement result

### 3. Decode Table
| Basis | Measurement | Bits |
|-------|------------|------|
| Z | 0 | `00` |
| Z | 1 | `01` |
| X | 0 | `10` |
| X | 1 | `11` |

### 4. Loop Through 204 Rounds
For each qubit:
1. Read `Qubit N/204`, `Basis : Z/X`, `Measurement of qubit 0 : 0/1`, `Measurement of qubit 1 : 0/1`
2. Send corrections on qubit 2: `X:2;` if m1=1, `Z:2;` if m0=1 (no trailing semicolon!)
3. Send the basis (`Z` or `X`)
4. Read `Measurement of qubit 2 : 0/1`
5. Append 2 bits to the bitstring

### 5. Decode the Flag
Convert the 408-bit string to bytes → ASCII → flag

## Key Gotchas

| Issue | Solution |
|-------|----------|
| Trailing semicolon in instructions | Server splits by `;` :  empty string causes "Invalid instruction" and connection close. Always `rstrip(";")` |
| No corrections needed (m0=0, m1=0) | Send a dummy gate like `X:0` (no semicolon) on an already-measured qubit |
| Wrong qubit for corrections | Must be qubit **2** (Bob's qubit), not qubit 1 |
| Empty instructions string | Server rejects and closes connection :  always send at least one gate |

## Files
- Solver: `solve.py`

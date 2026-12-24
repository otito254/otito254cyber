# Executive Report: HTB Flagportation Challenge Resolution

## Summary
Successfully solved the **Flagportation** quantum computing challenge on Hack The Box, implementing a client for the QTT (Qubitrix Teleporter Terminal) that completes the quantum teleportation protocol for 204 qubit rounds and recovers the flag.

## Challenge Context
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: TCP service on `154.57.164.64:32141`
- **Platform**: Hack The Box

## Problem Statement
Qubitrix's QTT terminal teleports a secret flag one qubit at a time. For each of 204 qubits, the server performs the teleportation protocol and asks you to apply the feed-forward correction gates (Pauli X and Z) on Bob's qubit before measuring in the announced basis. The decoded 2-bit chunks reconstruct the flag.

## Solution Approach
1. **Connect** to the QTT terminal via TCP
2. **For each round (1–204)**:
   - Read the round number, measurement basis (Z or X), and Alice's two measurement results (m0, m1)
   - Send Pauli corrections on Bob's qubit (q2): X if m1=1, Z if m0=1
   - Send the measurement basis to the server
   - Read Bob's measurement result on q2
   - Decode 2 bits based on basis and result
3. **Concatenate** all 408 bits → bytes → ASCII → flag

## Technical Implementation

### Quantum Teleportation Protocol
Standard 3-qubit teleportation:
1. **Bell pair creation**: H on q1, CNOT(q1, q2)
2. **Alice's encoding**: CNOT(q0, q1), H on q0
3. **Alice measures** q0, q1 in Z basis → classical bits (m0, m1)
4. **Bob's corrections**: Apply X if m1=1, Z if m0=1 on q2
5. **Bob measures** q2 in the announced basis

### Encoding Table
The server encodes each 2-bit chunk as a qubit state:
- `00` → |0⟩, basis Z
- `01` → |1⟩, basis Z
- `10` → |+⟩, basis X
- `11` → |−⟩, basis X

### Decoding Table
After teleportation and corrections, measuring q2 in the announced basis gives:
| Basis | Result | Bits |
|-------|--------|------|
| Z | 0 | `00` |
| Z | 1 | `01` |
| X | 0 | `10` |
| X | 1 | `11` |

### Key Implementation Detail
The server parses instructions by splitting on `;`. A trailing semicolon creates an empty string that causes "Invalid instruction" and closes the connection. The solver must `rstrip(";")` after building the instruction string.

## Execution Results
```
[*] 20/204: HTB{c...
[*] 40/204: HTB{c0mpL3...
[*] 60/204: HTB{c0mpL371ng_...
...
[+] Decoded (408 bits):
    HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}
[+] FLAG: HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}
```

## Security Implications
1. **Quantum teleportation requires classical communication** :  the server sends measurement results that must be processed by the client
2. **Feed-forward corrections are critical** :  missing or wrong corrections produce wrong measurement results
3. **Protocol validation** :  the server validates instruction format strictly (no trailing semicolons, valid gates only)
4. **Error handling** :  invalid input closes the connection, requiring reconnection and replay

## Key Learnings
1. Quantum teleportation transfers an unknown qubit state using entanglement + 2 classical bits
2. The 2 classical bits determine which Pauli correction to apply (X and/or Z)
3. The measurement basis must match the encoding basis to recover the correct bit
4. Input validation in network protocols can be strict :  edge cases (empty instructions, trailing separators) cause failures
5. The encoding maps 2-bit chunks to non-orthogonal states (|0⟩, |1⟩, |+⟩, |−⟩), requiring basis-aware measurement

## Artifacts
- Solver: `solve.py`
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For quantum protocol challenges:
1. Read the server source code if available to understand the exact protocol
2. Pay attention to input parsing edge cases (trailing separators, empty strings)
3. Implement the full protocol correctly :  corrections are not optional
4. Handle connection errors gracefully (reconnect and replay)

## Flag
`HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}`

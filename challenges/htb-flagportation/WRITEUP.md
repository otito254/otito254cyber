# HTB Flagportation :  Writeup

## Challenge Information
- **Name**: Flagportation
- **Platform**: HackTheBox
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: `154.57.164.64:32141` (QTT :  Qubitrix Teleporter Terminal)

## Description
Qubitrix transmits their most sensitive data to its partners using a strange quantum system through a terminal called QTT. The terminal access does not require any authentication, so your first mission is to reverse-engineer the connection, and capture what was never meant to be seen.

## Solution Overview

### The Challenge
This is a quantum teleportation challenge. The server teleports each 2-bit chunk of the flag using a 3-qubit circuit. You act as Bob: after Alice measures her two qubits (q0, q1) and sends the results, you must apply Pauli corrections (X and Z) on your qubit (q2) before measuring it in the announced basis.

### Protocol Flow
```
Server: Qubit N/204
        Basis : Z|X
        Measurement of qubit 0 : 0|1
        Measurement of qubit 1 : 0|1
        Specify the instructions : <- you send corrections
Server: Specify the measurement basis : <- you send Z or X
Server: Measurement of qubit 2 : 0|1
        Qubit N+1/204
        ...
```

### Solution
For each of 204 rounds:
1. Parse basis and Alice's measurements (m0, m1)
2. Send corrections on qubit 2: `X:2;` if m1=1, `Z:2;` if m0=1 (no trailing semicolon)
3. Send the basis (`Z` or `X`)
4. Read `Measurement of qubit 2 : 0|1`
5. Decode: Z→00/01, X→10/11

### Decode Table
| Basis | Measurement | Bits |
|-------|------------|------|
| Z | 0 | `00` |
| Z | 1 | `01` |
| X | 0 | `10` |
| X | 1 | `11` |

### Full Exploit
```python
from pwn import *
import re

context.log_level = "error"

io = remote("154.57.164.64", 32141)
bits_str = b""

for i in range(204):
    io.recvuntil(b"Qubit ")
    qnum_str = io.recvuntil(b"/204").decode().replace("/204", "").strip()
    io.recvuntil(b"Basis : ")
    basis = io.recv(1)
    io.recvuntil(b"Measurement of qubit 0 : ")
    q0 = io.recv(1)
    io.recvuntil(b"Measurement of qubit 1 : ")
    q1 = io.recv(1)
    io.recvuntil(b"Specify the instructions :")
    
    # Corrections on qubit 2 :  NO trailing semicolon
    instructions = ""
    if q1 == b"1":
        instructions += "X:2;"
    if q0 == b"1":
        instructions += "Z:2;"
    if not instructions:
        instructions = "X:0"
    else:
        instructions = instructions.rstrip(";")
    
    io.sendline(instructions.encode())
    
    io.recvuntil(b"Specify the measurement basis :")
    io.sendline(basis)
    
    io.recvuntil(b"Measurement of qubit 2 : ")
    q2 = io.recv(1)
    
    if basis == b"Z":
        bits = b"00" if q2 == b"0" else b"01"
    else:
        bits = b"10" if q2 == b"0" else b"11"
    
    bits_str += bits

# Decode
binary_string = bits_str.decode('ascii')
bytes_list = [binary_string[i:i+8] for i in range(0, len(binary_string), 8)]
chars = [chr(int(byte, 2)) for byte in bytes_list]
result_string = ''.join(chars)
print(f"FLAG: {result_string}")
io.close()
```

## Flag
`HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}`

## Technical Deep Dive

### Quantum Teleportation
Quantum teleportation transfers an unknown qubit state using:
1. **Entanglement**: A Bell pair shared between Alice (q1) and Bob (q2)
2. **Bell measurement**: Alice measures her qubit (q0) and her half of the Bell pair (q1) in the Z basis, obtaining 2 classical bits (m0, m1)
3. **Feed-forward corrections**: Bob applies X if m1=1 and Z if m0=1 on his qubit (q2)
4. **Measurement**: Bob measures his qubit in the appropriate basis

The original state of q0 is destroyed by Alice's measurement, but Bob's qubit now holds the same state (up to the corrections).

### The Server's Circuit (from server.py)
```
q0 (state to teleport) :  CNOT(0,1) :  H(0) :  measure Z
q1 (Bell half)        :  H(1) :  CNOT(1,2) :  CNOT(0,1) :  measure Z
q2 (Bob's qubit)      :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  :  measure (announced basis)
```

### Why the Corrections Work
After Alice's measurement, Bob's qubit q2 is in one of four states:
- (m0=0, m1=0): |ψ⟩ (no correction)
- (m0=0, m1=1): X|ψ⟩ (apply X)
- (m0=1, m1=0): Z|ψ⟩ (apply Z)
- (m0=1, m1=1): XZ|ψ⟩ (apply both)

Applying the correct Pauli corrections returns q2 to the original state |ψ⟩.

### The Encoding
The server encodes each 2-bit chunk as a qubit:
- `00` → |0⟩ (Z basis)
- `01` → |1⟩ (Z basis)
- `10` → |+⟩ = (|0⟩+|1⟩)/√2 (X basis)
- `11` → |−⟩ = (|0⟩−|1⟩)/√2 (X basis)

The basis tells you which measurement to perform:
- Z basis: |0⟩→0, |1⟩→1 (and |±⟩ are superpositions → but the encoded states are exactly |0⟩/|1⟩ for Z basis)
- X basis: |+⟩→0, |−⟩→1 (and |0⟩/|1⟩ are superpositions → but the encoded states are exactly |+⟩/|−⟩ for X basis)

### The Trailing Semicolon Bug
The server's `apply_instructions` splits by `;`:
```python
instructions = instructions.split(";")
for instr in instructions:
    parts = instr.split(":")
    if len(parts) != 2:
        print(f"Invalid instruction: {instr}...")
        return None
```

A trailing semicolon creates an empty string `""` which splits to `[""]` (length 1 ≠ 2), triggering the error and closing the connection. The solver must `rstrip(";")` to avoid this.

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Trailing semicolon in instructions | `rstrip(";")` :  server splits by `;` and rejects empty strings |
| Empty instructions when m0=m1=0 | Send a dummy gate like `X:0` (no semicolon) on an already-measured qubit |
| Wrong qubit for corrections | Must be qubit **2** (Bob's), not qubit 1 |
| Sending basis without newline | Use `io.sendline()` which adds `\n` |
| Not reading the full response | Use `recvuntil` with the correct markers |

## Key Takeaways
1. Quantum teleportation requires classical communication + feed-forward corrections
2. The 2 classical bits determine which Pauli corrections to apply
3. Input parsing edge cases (trailing semicolons, empty strings) can cause connection closure
4. Basis-aware decoding is essential :  the same measurement result means different bits depending on basis
5. The challenge teaches fundamental quantum information concepts (teleportation, Bell pairs, Pauli corrections)

## Flag
`HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}`

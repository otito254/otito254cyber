# HTB Global Hyperlink Zone :  Runbook

## Challenge Overview
- **Platform**: HackTheBox
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: `154.57.164.80:44577` (TCP socket)
- **Flag**: `HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}`

## Prerequisites
- Basic understanding of quantum computing
- Python / netcat for connecting
- Qiskit knowledge (optional :  solution is simple)

## Quick Start
```bash
nc 154.57.164.80 44577
# Send: H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

## Solution Steps

### 1. Connect to Target
```bash
nc 154.57.164.80 44577
```
The server prints an ASCII art banner and asks for instructions.

### 2. Understand the Challenge
The server builds a 5-qubit quantum circuit from your input, runs 256 shots on the QASM simulator, and checks:
- **Condition 1**: `shares[0] == shares[1] == shares[3]` :  qubits 0, 1, 3 must measure identically
- **Condition 2**: `shares[2] == shares[4]` :  qubits 2, 4 must measure identically
- **Condition 3**: `shares[4] != shares[0]` :  the two groups must differ
- **Condition 4**: No all-0x00 or all-0xFF shares (avoids trivial all-0/all-1 states)

### 3. Send the Solution
```
H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

### 4. Get the Flag
```
Hyperlink initialized successfully! Connection ID: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}
```

## How the Solution Works

### Quantum Circuit
The solution builds this circuit:

```
Qubit 0: H ──●─────────
Qubit 1: H ──X─────────
Qubit 2: H ────────●──
Qubit 3: H ────────X──
Qubit 4: H ────────X──
```

Wait, let me re-explain. The gates are:

| Gate | Parameters | Effect |
|------|-----------|--------|
| `H:0` | target=0 | Hadamard on qubit 0 :  creates superposition |
| `CX:0,1` | control=0, target=1 | CNOT :  copies qubit 0 to qubit 1 |
| `CX:0,3` | control=0, target=3 | CNOT :  copies qubit 0 to qubit 3 |
| `H:2` | target=2 | Hadamard on qubit 2 :  independent superposition |
| `CX:2,4` | control=2, target=4 | CNOT :  copies qubit 2 to qubit 4 |

### Why This Works
1. **H:0** :  Qubit 0 enters superposition (50% |0⟩, 50% |1⟩)
2. **CX:0,1** :  CNOT entangles qubit 1 with qubit 0 (they always match)
3. **CX:0,3** :  CNOT entangles qubit 3 with qubit 0 (all three match)
4. **H:2** :  Qubit 2 enters independent superposition
5. **CX:2,4** :  CNOT entangles qubit 4 with qubit 2 (both match)

**Group A (0,1,3)**: All measure identically (same bit pattern across all 256 shots)
**Group B (2,4)**: All measure identically (same bit pattern across all 256 shots)
**Difference**: Group A and Group B have different patterns because their Hadamard gates are independent

The `shares` are the accumulated measurement bitstrings converted to bytes :  each group produces a consistent 256-bit string.

### Gate Format
- `H:<target>` :  Hadamard gate on target qubit
- `CX:<control>,<target>` :  CNOT (controlled-X) gate

## Verification Checklist
- [ ] Connect to target via TCP
- [ ] Read the "Specify the instructions :" prompt
- [ ] Send the gate sequence
- [ ] Receive "Hyperlink initialized successfully!"
- [ ] Extract the flag from the response

## Common Pitfalls
| Issue | Solution |
|-------|----------|
| Wrong gate format | Must be `<gate>:<params>` separated by semicolons |
| Only one instruction | Need multiple gates :  H then CX pairs |
| All-0/all-1 shares | Use H gates to create superposition (avoids trivial states) |
| Not reading prompt first | Wait for "Specify the instructions :" before sending |

## Files
- Exploit: `exploit.py`

# HTB Global Hyperlink Zone :  Writeup

## Challenge Information
- **Name**: Global Hyperlink Zone
- **Platform**: HackTheBox
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: `154.57.164.80:44577` (TCP socket)

## Description
Beneath Qubitrix's corporate towers lies the Global Hyperlink Zone :  their prototype quantum internet. Its five access nodes authenticate through specific quantum gate patterns. Retrieve the sequence, stabilize the hyperlink, and force entry into their hidden backbone. One wrong move, and the link collapses.

## Solution Overview

### The Challenge
This is a quantum computing challenge. You must construct a 5-qubit quantum circuit using Hadamard (H) and CNOT (CX) gates that produces specific measurement correlations when run on a quantum simulator.

### Validation Logic
The server:
1. Builds a QuantumCircuit(5) from your gate instructions
2. Runs 256 shots on the QASM simulator
3. Checks:
   - `shares[0] == shares[1] == shares[3]` :  qubits 0, 1, 3 must match
   - `shares[2] == shares[4]` :  qubits 2, 4 must match
   - `shares[4] != shares[0]` :  groups must differ
   - No share is all-0x00 or all-0xFF (trivial states rejected)

### Solution
```
H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

## Step-by-Step Solution

### Step 1: Connect
```bash
nc 154.57.164.80 44577
```
The server prints an ASCII art banner and:
```
Welcome to the Global Hyperlink Zone! The first quantum internet prototype by Qubitrix.
Please send the instructions to initialize the hyperlink.

Specify the instructions :
```

### Step 2: Understand the Constraints
- 5 qubits (0-4)
- Must have 3 correlated qubits (0,1,3) and 2 correlated qubits (2,4)
- The two groups must produce different measurement patterns
- Trivial all-0/all-1 states are rejected

### Step 3: Design the Circuit

**Group A (qubits 0,1,3)** :  Start with superposition on qubit 0, then CNOT to copy:
```
H:0         → qubit 0 in superposition
CX:0,1      → qubit 1 matches qubit 0
CX:0,3      → qubit 3 matches qubit 0
```

**Group B (qubits 2,4)** :  Independent superposition on qubit 2, then CNOT to copy:
```
H:2         → qubit 2 in superposition (independent from qubit 0)
CX:2,4      → qubit 4 matches qubit 2
```

### Step 4: Send the Solution
Send the semicolon-delimited gate sequence:
```
H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

### Step 5: Receive Flag
```
Hyperlink initialized successfully! Connection ID: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}
Specify the instructions :
```

## Flag
`HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}`

## Technical Deep Dive

### Quantum Circuit Visualization
```
Qubit 0: ──H──●──────────
Qubit 1: ─────X──────────
Qubit 2: ─────────H──●──
Qubit 3: ───────────X──
Qubit 4: ────────────X──
```

### Gate Format
The server parses instructions in `<gate>:<params>` format, semicolon-separated:
- `H:<target>` :  Hadamard gate
- `CX:<control>,<target>` :  CNOT gate (control and target must differ)

### Why This Satisfies All Constraints

**Constraint 1**: `shares[0] == shares[1] == shares[3]`
- Qubit 0 starts in superposition (H gate)
- CNOT(0→1) makes qubit 1 identical to qubit 0
- CNOT(0→3) makes qubit 3 identical to qubit 0
- All three produce the same measurement pattern across all 256 shots

**Constraint 2**: `shares[2] == shares[4]`
- Qubit 2 starts in superposition (H gate)
- CNOT(2→4) makes qubit 4 identical to qubit 2
- Both produce the same measurement pattern

**Constraint 3**: `shares[4] != shares[0]`
- Group A (0,1,3) and Group B (2,4) have independent Hadamard gates
- The random measurement sequences are independent :  they will differ
- With 256 shots, the probability of two independent sequences being identical is ~2^-256

**Constraint 4**: No all-0x00 or all-0xFF shares
- Hadamard gates create superposition, preventing trivial all-0 or all-1 outcomes
- The CNOT gates propagate these non-trivial patterns

### Quantum Principles Illustrated
1. **Superposition** :  Hadamard gate creates (|0⟩ + |1⟩)/√2
2. **Entanglement** :  CNOT creates correlated states (control and target measure identically)
3. **Measurement correlation** :  Running 256 shots produces consistent bitstrings for entangled qubits
4. **Independence** :  Separate Hadamard sources produce independent random sequences

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| No Hadamard gate | All-0 or all-1 states are rejected :  always include H gates |
| Wrong gate format | Must be `H:<target>` or `CX:<control>,<target>` |
| Single group only | Need both groups (3 qubits + 2 qubits) |
| CNOT control = target | Server rejects :  parameters must differ |
| Not sending newline | Ensure the instruction ends with `\n` |

## Key Takeaways
1. Quantum challenges require understanding both the gate operations and the validation logic
2. Hadamard gates provide randomness (superposition); CNOT gates provide deterministic correlation
3. The combination allows satisfying complex multi-qubit constraints
4. Server-side simulation (256 shots) means you're validating statistical properties
5. The challenge is an excellent introduction to quantum circuit design

## Flag
`HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}`

# Executive Report: HTB Global Hyperlink Zone Challenge Resolution

## Summary
Successfully solved the **Global Hyperlink Zone** quantum computing challenge on Hack The Box, constructing a 5-qubit quantum circuit with Hadamard and CNOT gates that satisfies the measurement correlation constraints and receives the flag.

## Challenge Context
- **Category**: Quantum Computing
- **Difficulty**: Very Easy
- **Target**: TCP service on `154.57.164.80:44577`
- **Platform**: Hack The Box

## Problem Statement
A quantum internet prototype requires constructing a 5-qubit gate sequence that produces specific measurement correlations across qubits. The server validates that:
1. Qubits 0, 1, 3 produce identical measurement patterns
2. Qubits 2, 4 produce identical measurement patterns
3. The two groups produce different patterns
4. No share is all-zeros or all-ones (trivial states rejected)

## Solution Approach
1. **Understand the constraints** :  Three qubits must be correlated, two must be correlated, groups must differ
2. **Use Hadamard gates** :  Create superposition on qubits 0 and 2 (avoids trivial all-0/all-1)
3. **Use CNOT gates** :  Copy measurements to create within-group correlations
4. **Send the gate sequence** :  `H:0;CX:0,1;CX:0,3;H:2;CX:2,4`

## Technical Implementation

### Quantum Circuit Design
```
Qubit 0: H ──●─────────
Qubit 1: X ──X─────────
Qubit 2: H ────────●──
Qubit 3: X ────────X──
Qubit 4: X ────────X──
```

### Gate Sequence
```
H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

### How It Works
- **H:0** :  Hadamard on qubit 0: creates superposition (|0⟩ + |1⟩)/√2
- **CX:0,1** :  CNOT: qubit 1 becomes correlated with qubit 0 (same measurement)
- **CX:0,3** :  CNOT: qubit 3 becomes correlated with qubit 0 (same measurement)
- **H:2** :  Hadamard on qubit 2: independent superposition
- **CX:2,4** :  CNOT: qubit 4 becomes correlated with qubit 2

The two groups have independent superposition sources, so their measurement patterns differ across all 256 shots, while within each group all qubits produce identical patterns.

### Quantum Principles
- **Hadamard gate (H)**: Creates superposition :  essential to avoid trivial all-0/all-1 states
- **CNOT gate (CX)**: Entangles two qubits :  target takes the value of control (perfect correlation)
- **Measurement**: Running 256 shots produces a consistent bitstring for correlated qubits

## Execution Results
```
$ nc 154.57.164.80 44577
Welcome to the Global Hyperlink Zone!
Specify the instructions : H:0;CX:0,1;CX:0,3;H:2;CX:2,4
Hyperlink initialized successfully! Connection ID: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}
```

## Security Implications
1. **Quantum circuits must satisfy specific measurement correlations** :  designed to verify correct entanglement patterns
2. **Trivial states are rejected** :  all-0/all-1 circuits are considered invalid (too easy)
3. **CNOT provides perfect correlation** :  target always matches control
4. **Independent superposition sources produce different patterns** :  satisfies the "groups must differ" constraint

## Key Learnings
1. Quantum circuits can encode validation logic :  the server simulates and checks measurement statistics
2. Hadamard creates randomness/superposition; CNOT creates deterministic correlation
3. Combining both allows satisfying complex multi-qubit constraints
4. The challenge teaches fundamental quantum computing concepts (superposition, entanglement, measurement correlation)
5. Input validation is strict :  format must be `<gate>:<params>` separated by semicolons

## Artifacts
- Exploit: `exploit.py`
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For quantum challenges:
1. Read the server logic to understand validation constraints
2. Map constraints to quantum gates (superposition for randomness, CNOT for correlation)
3. Avoid trivial states :  always include H gates
4. Test iteratively :  the server gives immediate feedback

## Flag
`HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}`

# Noisy Vault :  Technical Write-up

## Challenge overview
- **Name:** Noisy Vault
- **Platform:** Hack The Box
- **Difficulty:** Easy (260 XP)
- **Target:** `154.57.164.71:35512`
- **Category:** Quantum / noise mitigation
- **Flag:** `HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}`

## Source
The challenge distributes `quantum_noisy_vault/server.py`. A `Vault` object holds a 64-bit
`secret_key`, a 13-qubit-equivalent processor is modeled as 64 data qubits + 16 ancilla
qubits (80 total) on `AerSimulator(method="matrix_product_state")` with a noise model.

## How the vault works
### State preparation
For each bit of the 64-bit `secret_key`, an `X` gate is applied to data qubit `i` when the
bit is `"1"`. After preparation, data qubit `i` is in `|secret_key[i]>` :  measuring it
directly yields the key bit (modulo noise).

### The Oracle (one call only)
`max_oracle_calls = 1`. The player submits a circuit string `GATE:p1,p2;...`. The server:
1. Builds the circuit (supports `X,Y,Z,H,S,SDG,T,TDG`, `CX,CZ,SWAP`, `CCX`, `RX/RY/RZ/PHASE`).
2. Validates it after transpilation (`optimization_level=3`, noise-model basis gates):
   - `data_ancilla_links >= total_data_qubits // 4 == 16`
   - `active_ancillas >= ancilla_qubits // 4 == 4`
   Rejection consumes **no** query budget, so invalid circuits may be retried.
3. Applies 6 idle cycles (`id` on every qubit).
4. Measures data qubits `0..63` and returns 4096 shot counts.

### The unlock attempt (one shot only)
`attempt_unlock()` compares the player's input to `secret_key`; a match prints the flag from
`flag.txt`, otherwise lockdown. Exactly one attempt per connection.

## Noise model
| Error | Gates | Rate |
|---|---|---|
| Single-qubit depolarizing + amplitude damping | `x,y,z,h,s,sdg,t,tdg,rx,ry,rz,p,id` | 0.008 + 0.006 |
| Two-qubit depolarizing | `cx,cz,swap` | 0.02 |
| Measurement depolarizing (bit flip) | `measure` | 0.01 |

Each shot therefore has only a few-percent chance of flipping any given data bit.

## Solution
### Circuit
Use a CNOT from each data qubit `i` (0..15) to ancilla qubit `64 + (i % 4)`:
```
CX:0,64;CX:1,65;...;CX:15,67
```
This yields exactly 16 data-ancilla links and 4 active ancillas :  meeting the validation
thresholds. Because the data qubit is the CNOT **control**, its computational-basis value is
preserved; only noise disturbs it. Ancilla qubits are never measured, so entangling them does
not alter the data readout.

### Key recovery
From the 4096-shot counts, perform a per-bit majority vote over qubits 0..63 (Qiskit count
strings are ordered with the highest-index qubit on the left, so qubit `i` is `bitstring[-(i+1)]`).
With ~4% per-shot bit error and 4096 shots, the probability of a wrong majority is
negligible.

### Verification (local, before live)
Simulated the full flow (prepare + CNOT circuit + idle cycles + noisy measurement) against 5
random 64-bit keys with `qiskit`/`qiskit-aer`: 5/5 recovered exactly. Then connected to the
live service :  one oracle call, one unlock attempt, both succeeded.

## Live execution
```
$ qenv/bin/python solve.py
[+] Got 4096 shots, 2665 distinct outcomes
[+] Recovered key: 0101100110101001110111100001011111111110110000101000000001000011
>
[+] Access Granted! The vault opens: HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}
```

## Notes
- `basis_gates` includes `cx`, so CNOTs pass through transpilation unchanged; they are not
  eliminated even though ancillas are unmeasured (the transpiler preserves the full unitary).
- Idle `id` gates add noise to every data qubit (6 cycles), but majority vote absorbs it.
- A single connection must be used for both the oracle query and the unlock attempt, since
  each connection generates a fresh random `secret_key`.

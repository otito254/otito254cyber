# Noisy Vault :  Runbook

## Objective
Recover the 64-bit quantum vault access code from a single noisy oracle measurement and
unlock the vault before the one-shot lockdown.

## Target
- Host: `154.57.164.71:35512`
- Flag: `HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}`

## Prerequisites
- Python 3 with `qiskit` and `qiskit-aer` (for local simulation only; the live solver uses
  plain sockets).
- Solver script: `POC.md` / `solve.py`.

## Procedure
1. Connect to `154.57.164.71:35512`.
2. Read the banner/menu (`Choice >` prompt).
3. Select `1` :  Access Quantum Oracle (single query).
4. Submit the corrective circuit:
   `CX:0,64;CX:1,65;CX:2,66;CX:3,67;CX:4,68;CX:5,69;CX:6,70;CX:7,71;CX:8,72;CX:9,73;CX:10,74;CX:11,75;CX:12,76;CX:13,77;CX:14,78;CX:15,79`
   - This provides 16 data->ancilla CNOTs across ancillas 64–67.
   - Validation requires `>= 16` data-ancilla links and `>= 4` active ancillas :  met exactly.
5. Read `[Oracle] Results: {JSON counts}` (4096 shots).
6. Compute per-bit majority vote over qubits 0–63 (rightmost count char = qubit 0).
7. Return to the menu (`Choice >`).
8. Select `2` :  Enter Vault Access Code.
9. Submit the recovered 64-bit key.
10. On success: `Access Granted! The vault opens: HTB{...}`.

## Circuit rationale
- Data qubit `i` starts in `|secret_key[i]>` (X-prepared).
- CNOT with data as **control** leaves the data value intact, so measuring data qubits still
  exposes the key.
- Ancilla CNOTs satisfy structural validation without corrupting the readout (ancillas are
  not measured).
- Noise (~4% per bit per shot) is overcome by majority vote over 4096 shots.

## Constraints / risks
- **One oracle call per connection.** An invalid circuit is rejected without consuming the
  budget and may be retried; a valid circuit consumes it permanently.
- **One unlock attempt per connection.** The key must be correct on the first try.
- Each connection generates a fresh random `secret_key` :  oracle and unlock must share a
  connection.

## Validation (performed)
- Local simulation with the real noise model: 5/5 random 64-bit keys recovered exactly.
- Live run: 4096 shots obtained, key recovered, flag captured on first attempt.

# Noisy Vault :  Executive Report

## Challenge
- **Name:** Noisy Vault
- **Platform:** Hack The Box
- **Difficulty:** Easy (260 XP)
- **Target:** `154.57.164.71:35512`
- **Category:** Quantum / noise mitigation
- **Status:** Solved
- **Flag:** `HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}`

## Summary
The city's central vault is protected by a simulated 13-qubit-equivalent quantum processor
(64 data qubits + 16 ancilla qubits) whose 64-bit access key decays under constant
decoherence. Players get **one oracle query** to submit a noise-mitigating quantum circuit
and receive 4096 noisy measurement shots, then **one unlock attempt** to enter the key.

## Approach
1. Prepare each data qubit in `|key[i]>` (server-side X-preparation).
2. Submit a circuit of CNOTs from data qubits 0–15 (controls) to ancilla qubits 64–67
   (targets). This satisfies the oracle's structural-activity validation (>=16 data-ancilla
   links, >=4 active ancillas) while leaving the data qubits' computational-basis values
   intact (CNOT control is undisturbed).
3. Measure the 64 data qubits over 4096 shots; per-bit majority vote removes the ~4%
   per-shot noise (measurement + two-qubit + single-qubit depolarizing + 6 idle cycles).
4. Submit the recovered key on the single unlock attempt.

## Outcome
- 4096 shots obtained from the live oracle.
- 64-bit key recovered exactly via majority vote.
- Vault unlocked on the first attempt; flag captured.

## Verification
- Local simulation against the real noise model: 5/5 random keys recovered exactly before
  touching the live service.
- Live execution succeeded on the first oracle call and first unlock attempt.

## Artifacts
- `POC.md` :  live solver script and execution log
- `WRITEUP.md` :  technical deep-dive (circuit design, noise analysis, bit ordering)
- `RUNBOOK.md` :  repeatable operational procedure

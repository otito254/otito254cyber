# Magic Vault :  Proof of Concept

## Prerequisites
Python 3 with `web3` (v8) and `eth-account`. Solidity compilation via `py-solc-x` (solc 0.8.13).

Target (this instance): http://154.57.164.81:38931

## Run
```
cd /home/scop/.hermes/cache/scratch/htb-magic-vault
python3 deploy_attack.py
```
`deploy_attack.py`:
1. Reads `/connection_info` (or hardcodes key/address/target).
2. Compiles `attacker/Attacker.sol` (solc 0.8.13).
3. Deploys `Attacker` with args `(vaultAddress, passphraseBytes32)`.
4. Calls `attacker.attack()` → `vault.unlock(password)` + `vault.claimContent()`.
5. Queries `vault.mapHolder()` and GETs `/flag`.

## Expected output
```
deploy status 1 addr 0xaEDa195771F0258E5f08b4FA3107Fe58b6e693Ab
attack status 1
mapHolder 0xaEDa195771F0258E5f08b4FA3107Fe58b6e693Ab
HTB{3ve2yth1n9_15_pu811c_1n_7h3_810ckch41n}
```

## Verification
- `mapHolder` returned the attacker address, not the Vault target, so `Setup.isSolved()` = true.
- `/flag` returned the flag and reset the chain.

## Notes
- If the chain restarts (`/restart`), addresses change; re-fetch `/connection_info` and redeploy.
- Direct EOA calls to `unlock` revert (`Case 2 failed`); the in-contract attacker is required to observe identical blockhash/nonce state as `msg.sender`.

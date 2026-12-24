# Magic Vault :  Executive Report

## Challenge
HTB blockchain lab "Magic Vault" (Easy), target `154.57.164.81:38931`.
Status: SOLVED. Flag: `HTB{3ve2yth1n9_15_pu811c_1n_7h3_810ckch41n}`.

## Business impact
The vault contract stored a secret `passphrase` as `private` and derived a one-time unlock password from on-chain block hashes and a contract-local nonce. Because all contract storage and block data are publicly readable on-chain, and because `_magicPassword()` is deterministic from public values, an attacker who controls `msg.sender` (a deployed contract) can reconstruct the exact password in the same transaction and claim the vault contents.

## Root cause
"Everything is public in the blockchain": `private` state variables are readable via `eth_getStorageAt`, and block hashes are available to any contract in the same block. The unlock logic compared attacker-controlled input against a value derived solely from public on-chain data, with no secret entropy bound to the caller.

## Remediation
- Do not rely on `blockhash`, `block.timestamp`, or `block.number` as secret randomness.
- Do not treat `private` variables as secret; encrypt off-chain or use a commitment/reveal scheme with user-supplied entropy.
- Bind unlock authorization to a caller-provided secret or signature, not to publicly reproducible on-chain values.
- Consider access controls so `claimContent()` cannot be set to an arbitrary `msg.sender` without proof of legitimate unlock.

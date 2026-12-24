# Magic Vault :  Runbook

Target: http://154.57.164.81:38931 (HTB blockchain lab)
Flag: `HTB{3ve2yth1n9_15_pu811c_1n_7h3_810ckch41n}`

## Connection info
GET `/connection_info` returns:
- PrivateKey: `0x7a3f35d9026d97ff9b9ccd073723259a29dfc6f6baeedd5d21e9c7a935bd68dc`
- Address: `0xC2729667dF3A198767E4D7571f758E4dEC38A5C4`
- TargetAddress (Vault): `0x6804D0d59Be25EbAcE952f50676ea31C69f4952D`
- setupAddress: `0xbf40dF7121a6a9CBbabEFac4aa88Fc4C6aF84689`
RPC: POST `/rpc`

## Endpoints (from /docs)
- `/restart` :  restarts the local chain (addresses change after restart).
- `/rpc` :  JSON-RPC endpoint for contract interaction.
- `/flag` :  returns the flag only after `isSolved()` is true, then resets the chain.
- `/connection_info` :  private key, user address, target address, setup address.

## Solve summary (reproducible steps)
1. Read Vault storage slot 2 → `passphrase` (Solidity `private` is on-chain public).
   `eth_getStorageAt(target, 2, 'latest')` = `0x290decd9548b62a8d60345a988386fc84ba6bc95484008f6362f93160ef3e563`
2. Deploy an attacker contract initialized with the Vault address and `passphrase`.
   The attacker re-implements Vault's internal `_magicPassword()` using the same inputs:
   - `blockhash(block.timestamp % 2 + 1)` and `blockhash(block.number - 2)`
   - `nonce` starting at 0, incremented per `_generateKey` call
   Because the attacker runs in the same block/tx, it observes identical blockhashes and nonce state.
3. Compute `owner = vault.owner()` (Setup contract address, low 64 bits used).
4. Build `password = (uint64(owner_low) << 64) | uint64(secretKey)` where `secretKey` is the low 64 bits of `_magicPassword()`.
5. Call `attacker.attack()` → `vault.unlock(password)` then `vault.claimContent()`.
6. `isSolved()` = `TARGET.mapHolder() != address(TARGET)` → true (mapHolder = attacker).
7. GET `/flag` → flag.

## Notes
- Direct EOA calls to `unlock` kept reverting (`Case 2 failed`) because the EOA cannot reproduce the exact `block.timestamp`/`block.number`/nonce sequence inside a single `eth_call` the way an in-contract call can; deploying an attacker that is `msg.sender` for the unlock call solved it.
- After `/restart`, addresses change; re-fetch `/connection_info`.

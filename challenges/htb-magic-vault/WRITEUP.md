# Magic Vault :  Technical Writeup

## Environment
- Host: Parrot OS
- Target: http://154.57.164.81:38931
- Tools: web3.py v8, eth-account, py-solc-x (solc 0.8.13), Python 3

## Contracts
Vault.sol key logic:
```
constructor(): owner = msg.sender; passphrase = bytes32(keccak256(abi.encodePacked(uint256(blockhash(block.timestamp))))); map = Map(address(this));
unlock(bytes16 _password):
    _secretKey = uint128(bytes16(_magicPassword()) >> 64)
    _input = uint128(_password)
    require(_input != _secretKey)        // Case 1
    require(uint64(_input) == _secretKey) // Case 2 -> low 64 bits of password == secretKey
    require(uint64(bytes8(_password)) == uint64(uint160(owner))) // Case 3 -> high 64 bits == low64(owner)
    isUnlocked = true
claimContent(): require(isUnlocked); map.holder = msg.sender
_magicPassword():
    _key1 = _generateKey(block.timestamp % 2 + 1)   // nonce 0
    _key2 = uint128(_generateKey(2))                 // nonce 1
    _secret = bytes8(bytes16(uint128(uint128(bytes16(bytes32(passphrase ^ _key1))) ^ _key2)))
    return (_secret >> 32 | _secret << 16)
_generateKey(reductor): ret = keccak256(abi.encodePacked(uint256(blockhash(block.number - reductor)) + nonce)); nonce++
Setup.isSolved(): TARGET.mapHolder() != address(TARGET)
```

## Storage layout
Slot 0: `map.holder` = target address
Slot 1: `owner` = `0xbf40dF7121a6a9CBbabEFac4aa88Fc4C6aF84689`
Slot 2: `passphrase` = `0x290decd9548b62a8d60345a988386fc84ba6bc95484008f6362f93160ef3e563` (readable despite `private`)

## Why direct EOA unlock failed
Calling `unlock` from an EOA reverts at Case 2. `_magicPassword()` reads `block.timestamp`, `block.number`, and mutates `nonce`; the exact values cannot be reproduced in a single off-chain `eth_call` because the EOA cannot make `vault` itself `msg.sender` inside the same deterministic evaluation, and block.timestamp can advance between calls.

## Exploit (attacker contract)
Deployed `Attacker` with constructor args `(vault, passphrase)`. It re-implements `_generateKey`/`_magicPassword()` identically, runs `attack()`:
1. `secret = _magicPassword()` (same blockhashes/nonce as Vault would see).
2. `ownerLow = uint64(uint160(vault.owner()))`.
3. `pw = (uint128(ownerLow) << 64) | uint64(secret)`.
4. `vault.unlock(bytes16(pw))` → passes Case 1/2/3.
5. `vault.claimContent()` → `map.holder = attacker`.

Result: deploy tx status 1, attack tx status 1, `mapHolder` = `0xaEDa195771F0258E5f08b4FA3107Fe58b6e693Ab` ≠ target → `isSolved()` true.

## Flag retrieval
GET `http://154.57.164.81:38931/flag` →
`HTB{3ve2yth1n9_15_pu811c_1n_7h3_810ckch41n}`

## Files
- `attacker/Attacker.sol` :  Solidity attacker contract (compiled with solc 0.8.13, deployed via web3.py).
- `deploy_attack.py` :  deployment + attack driver.

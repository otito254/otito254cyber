# EXECUTIVE REPORT :  HTB Honor Among Thieves

**Challenge:** Honor Among Thieves  
**Category:** Blockchain / Smart Contract  
**Difficulty:** Easy  
**Status:** Solved  
**Flag:** `HTB{d0n7_741k_11573n_70_3v3n75!}`  
**Target:** http://154.57.164.68:35479

---

## Summary

This challenge required interacting with a deployed Solidity smart contract on a local Ethereum-compatible chain. The `Rivals` contract holds an encrypted flag and its cryptographic hash in private storage variables. By reading contract storage directly via the JSON-RPC endpoint, we recovered the encrypted flag and its hash, brute-forced the plaintext flag whose keccak256 digest matched the stored hash, derived the XOR key, and submitted it through the contract's `talk(bytes32)` function. The contract recorded our wallet address as `solver`, completing the objective.

## Technical findings

| Item | Value |
|---|---|
| RPC endpoint | http://154.57.164.68:35479/rpc |
| Wallet address | 0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9 |
| Target contract | 0x239a514044451EF3ed2cb8337C00877aAe439fE2 |
| Setup contract | 0xb2032396820Db2bb149D46Edc1bF2D43d4fee878 |
| Storage slot 0 (`encryptedFlag`) | 0xd283f5e3...ab86fcfb |
| Storage slot 1 (`hashedFlag`) | 0x5fc60aca...9333992a |
| Recovered `talk()` key | 0x9ad7b798...cb3dd86 |
| Solving transaction | 0x114d7a2c6a...59f6 (status: success) |
| `solver` after exploit | 0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9 |

## Business impact (lab context)

Although this is a training environment, the pattern illustrates a real smart-contract risk: **private state variables are readable on-chain**. Marking a variable `private` in Solidity restricts read access from other contracts and the web3 UI, but the value is still stored in plaintext in contract storage and can be retrieved with `eth_getStorageAt`. Any secret embedded in contract bytecode or storage (flags, keys, passwords) is effectively public to anyone with RPC access.

## Recommendations

- Never store secrets (private keys, flags, passwords) in contract storage, even as `private`.
- If off-chain data must be committed on-chain, commit only a hash (as this contract does with `hashedFlag`) and keep the preimage secret off-chain.
- Use commit-reveal schemes or encrypted off-chain storage with on-chain verification when confidentiality is required.
- Treat all contract storage as public by default during design and threat modeling.

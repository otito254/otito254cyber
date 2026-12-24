# Distract and Destroy :  Executive Report

## Summary
- **Challenge:** Distract and Destroy (HTB)
- **Category:** Blockchain / Smart Contract
- **Difficulty:** Very Easy (130 XP)
- **Status:** Solved
- **Flag:** `HTB{tx.0r1gin_c4n_74k3_d0wn_4_m0n5732}`
- **Root cause:** Improper trust boundary between `tx.origin` and `msg.sender` combined with a state-locked `aggro` field (`tx.origin`-based access control bypass).

## Business impact
The challenge simulates a boss-fight smart contract (`Creature`) that guards a prize (its ether balance) behind a `lifePoints == 0` precondition in `loot()`. Due to the vulnerability, an attacker can reduce `lifePoints` to zero from a contract context while `msg.sender` differs from the recorded `aggro` address, then drain the contract's entire balance. In a real-world DeFi or gaming contract, this pattern would allow an attacker to bypass intended access controls and extract funds that should only be reachable by a designated party.

## Vulnerability
`Creature._isOffBalance()` returns `tx.origin != msg.sender`. `attack()` only applies damage when:
1. `_isOffBalance()` is `true` (caller is a contract, not an EOA directly), **and**
2. `aggro != msg.sender`.

`aggro` is permanently set to the first caller of `attack()` and never changes. Because `tx.origin` is always the original transaction signer (the EOA), any contract call originating from that EOA satisfies condition 1. Condition 2 is satisfied by ensuring `aggro` was previously locked to the EOA itself, so the attacker contract (a different address) is not `aggro`.

## Remediation
- Do not rely on `tx.origin` for authorization; use `msg.sender` consistently.
- If `tx.origin`-based checks are required, pair them with additional role/ownership validation rather than a simple inequality.
- Lock critical state (`aggro`) through an explicit, owner-controlled setter rather than first-caller capture.
- Use OpenZeppelin's `Ownable`/`AccessControl` patterns for gated state-changing functions.

## Evidence
- `Creature.sol` lines 20–28: damage applied only when `tx.origin != msg.sender && aggro != msg.sender`.
- `Setup.sol` `isSolved()`: `address(TARGET).balance == 0`.
- On-chain: `lifePoints` dropped from 1000 to 0 after the attacker contract call; `loot()` succeeded; target contract balance went to 0; `/flag` returned the flag.

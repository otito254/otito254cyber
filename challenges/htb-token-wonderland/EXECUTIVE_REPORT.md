# Executive Report :  Token to Wonderland

## Summary
A vulnerability in the `SilverCoin` token contract allowed a player to inflate their balance to effectively infinite via an unsigned-integer underflow in `transfer()`, then purchase the Golden Key item from the `Shop` contract. The challenge is solved when the player owns the Golden Key (item index 2).

## Impact
- Severity: High. The token's `transfer()` lacks an effective balance check due to integer underflow (Solidity 0.7.0, no SafeMath), enabling arbitrary balance inflation.
- The `Shop.buyItem()` relies on `transferFrom()` which checks balance, but the inflated balance bypasses it.
- Result: unauthorized acquisition of the Golden Key (the challenge's win condition).

## Root Cause
`SilverCoin.transfer()` computes `fromBalance - amount` in an unsigned context and checks `>= 0` (always true), then writes the underflowed value back as the new balance. Combined with a max-allowance bypass in `_spendAllowance()`, this lets an attacker spend far more than their legitimate 100 SVC holdings.

## Remediation
- Use SafeMath or Solidity ≥0.8.0 (built-in overflow checks) for all arithmetic.
- Replace `require(fromBalance - amount >= 0)` with `require(fromBalance >= amount)`.
- Treat `type(uint256).max` allowance as a special case carefully; ensure balance checks are never skipped.

## Flag
`HTB{und32f10w_70_937_7h3_k3y}`

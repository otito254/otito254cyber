# Writeup :  Token to Wonderland

## Challenge
HTB blockchain challenge. Goal: make `Setup.isSolved(player)` return true by becoming owner of the Golden Key (Shop item index 2).

## Contracts
- `Setup.sol`: mints 1e18 SVC to deployer, transfers 100 SVC to player, deploys Shop. `isSolved(player)` checks `Shop.viewItem(2).owner == player`.
- `Shop.sol`: items (Diamond Necklace 1,000,000; Ancient Stone 70,000; Golden Key 25,000,000). `buyItem(index)` calls `silverCoin.transferFrom(player, shop, price)` then sets owner.
- `SilverCoin.sol`: custom ERC20. `_transfer()` (used by `transfer()`) checks `fromBalance - amount >= 0` (uint underflow → always true). `_transferFrom()` (used by `transferFrom()`) checks `fromBalance >= amount` (correct). `_spendAllowance()` skips when allowance == `type(uint256).max`.

## Vulnerability
`transfer()` has no effective balance check; underflow inflates `_balances[from]`. Combined with max-allowance bypass, lets us afford the 25,000,000-priced key.

## Exploit
1. `silverCoin.approve(shop, 2^256-1)` :  max allowance so `_spendAllowance` skips.
2. `silverCoin.transfer(shop, 200)` with balance 100 → underflow → balance ≈ 2²⁵⁶.
3. `shop.buyItem(2)` → `_transferFrom` passes (huge balance) → player owns Golden Key.
4. `GET /flag` → `HTB{und32f10w_70_937_7h3_k3y}`.

## Notes
- SilverCoin address not exposed; retrieved from Shop storage slot 1.
- Solidity 0.7.0 has no built-in overflow protection; classic underflow.

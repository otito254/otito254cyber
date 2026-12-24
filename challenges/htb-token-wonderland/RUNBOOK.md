# RUNBOOK :  Token to Wonderland (Blockchain)

## Environment
- Target: `http://154.57.164.80:31208`
- RPC: `POST http://154.57.164.80:31208/rpc` (JSON-RPC 2.0)
- Tools: Python 3 + web3.py v8, eth_account
- Credentials from `GET /connection_info` (PrivateKey, Address, TargetAddress=Shop, setupAddress)

## Recon
1. `GET /connection_info` → save `PrivateKey`, `Address`, `TargetAddress`, `setupAddress` (single call; values rotate per call).
2. `GET /docs` → confirm blockchain challenge (Setup/Shop/SilverCoin contracts).
3. Unzip challenge archive `a12c7357-d856-4e10-9a28-e90ea69a5e6c.zip` (password `hackthebox`) → read `Setup.sol`, `Shop.sol`, `SilverCoin.sol`.

## Vulnerability
- `SilverCoin.transfer()` (Solidity 0.7.0, no SafeMath):
  ```solidity
  uint256 fromBalance = _balances[from];
  require(fromBalance - amount >= 0, ...);   // uint underflow: always true
  _balances[from] = fromBalance - amount;   // wraps to ~2^256
  ```
  Transferring more than your balance overflows the sender balance to ~2²⁵⁶.
- `_spendAllowance()` skips the allowance check when allowance == `type(uint256).max`, so a max approval lets `transferFrom` proceed without allowance decrement.
- `_transferFrom()` still checks `fromBalance >= amount`, so the inflated balance is required.

## Exploit steps
1. `silverCoin.approve(shop, 2^256-1)` (max allowance).
2. `silverCoin.transfer(shop, 200)` while balance is 100 → underflow → balance becomes ~2²⁵⁶.
3. `shop.buyItem(2)` (Golden Key, price 25,000,000) → succeeds → player owns key.
4. `GET /flag` → returns flag.

## Verify
- `shop.viewItem(2)` owner == player address.
- `setup.isSolved(player)` == true.
- Flag: `HTB{und32f10w_70_937_7h3_k3y}`

## Files
- Solver: `/home/scop/.hermes/cache/scratch/htb-token-wonderland/solve.py`
- Contracts: `/home/scop/.hermes/cache/scratch/htb-token-wonderland/blockchain_token_to_wonderland/`

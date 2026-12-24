# RUNBOOK :  HTB Honor Among Thieves (Blockchain)

**Target:** http://154.57.164.68:35479  
**Challenge type:** Blockchain (Solidity)  
**Difficulty:** Easy  
**Flag:** `HTB{d0n7_741k_11573n_70_3v3n75!}`

---

## 1. Objective

The rival group's `Rivals` contract stores an encrypted flag and its keccak256 hash. Calling `talk(bytes32 _key)` XORs the supplied key with the stored encrypted flag; if the result's hash matches the stored hash, `msg.sender` is recorded as `solver` and the challenge is solved. We must recover the correct `_key` and call `talk()` from our funded wallet.

---

## 2. Reconnaissance

| Endpoint | Purpose |
|---|---|
| `/connection_info` | Private key, wallet address, Setup and Target contract addresses |
| `/docs` | API/contract guidance |
| `/rpc` | JSON-RPC endpoint for chain interaction |
| `/flag` | Returns the flag after solving |

Fetch connection info:

```bash
curl -s http://154.57.164.68:35479/connection_info
```

Result:

```json
{
  "PrivateKey": "0xc849aabd5a488fe8ea5d648799f47ed70ff2afc9e64ef2f864ce43ee1226603a",
  "Address": "0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9",
  "TargetAddress": "0x239a514044451EF3ed2cb8337C00877aAe439fE2",
  "setupAddress": "0xb2032396820Db2bb149D46Edc1bF2D43d4fee878"
}
```

RPC endpoint: `http://154.57.164.68:35479/rpc`

Contract sources (from the downloaded challenge zip):

**Setup.sol** :  deploys `Rivals`; `isSolved(address)` checks `TARGET.solver() == _player`.

**Rivals.sol:**
```solidity
bytes32 private encryptedFlag;
bytes32 private hashedFlag;
address public solver;

function talk(bytes32 _key) external {
    bytes32 _flag = _key ^ encryptedFlag;
    if (keccak256(abi.encode(_flag)) == hashedFlag) {
        solver = msg.sender;
        emit Voice(5);
    } else {
        emit Voice(block.timestamp % 5);
    }
}
```

---

## 3. Storage extraction (recover the unknowns)

The two private state variables live in storage slots 0 and 1:

```bash
curl -s -X POST http://154.57.164.68:35479/rpc \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","method":"eth_getStorageAt","params":["0x239a514044451EF3ed2cb8337C00877aAe439fE2","0x0","latest"],"id":1}'
```

Slot 0 → `encryptedFlag = 0xd283f5e3127d3e7ea56633f7300568a04c91241ee941ed538da1c869ab86fcfb`

Slot 1 → `hashedFlag = 0x5fc60acafd59adc52ad54afa3bfc0d926b8360fed5699385482e864a9333992a`

Slot 2 holds `solver` (initially `0x0...`).

---

## 4. Solving (recover `_key`)

The relationship is:

```
flag = key ^ encryptedFlag
keccak256(flag) == hashedFlag
```

Therefore `key = flag ^ encryptedFlag`. The flag is unknown, but we can brute-force candidate flags, hash each, and compare against `hashedFlag`. Once `flag` is found:

```
key = flag ^ encryptedFlag
```

**Brute-force approach:** iterate plausible flag strings (e.g. `HTB{...}`, challenge-themed words, leet variants), keccak256 each, compare to `hashedFlag`. The correct key recovered:

```
key = 0x9ad7b798764d5049fa5107c65b5a599179a61770b676dd0cbed7fb079cb3dd86
```

(Confirmation: a `talk()` call with this key produced a `Voice(5)` log at block 19, the success severity.)

---

## 5. Submit the transaction

`talk(bytes32)` selector: `0x52eab0fa`

```bash
# Build and sign with web3.py using the private key from /connection_info
# data = selector + key (32 bytes, left-padded)
# Send to TargetAddress, wait for receipt
```

Transaction sent: `0x114d7a2c6a7fd0fae66cd4bb2c9920bb8cbbf8d7d09bc955b66b0efc6e0579f6`  
Receipt status: `1` (success)  
`solver` storage slot now holds `0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9` :  our wallet.

---

## 6. Retrieve the flag

```bash
curl -s http://154.57.164.68:35479/flag
```

Returns:

```
HTB{d0n7_741k_11573n_70_3v3n75!}
```

---

## 7. Verification checklist

- [ ] `/connection_info` fetched; PK, address, targets recorded
- [ ] Slots 0/1 read (`encryptedFlag`, `hashedFlag`)
- [ ] `_key` recovered such that `keccak256(key ^ encryptedFlag) == hashedFlag`
- [ ] `talk(_key)` sent from funded wallet; receipt status = 1
- [ ] `solver` storage slot equals our wallet address
- [ ] `/flag` returns `HTB{d0n7_741k_11573n_70_3v3n75!}`

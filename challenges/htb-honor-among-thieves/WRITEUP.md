# WRITEUP :  HTB Honor Among Thieves

**Category:** Blockchain  
**Difficulty:** Easy  
**Flag:** `HTB{d0n7_741k_11573n_70_3v3n75!}`

---

## Challenge overview

The scenario: eavesdrop on a rival group and steal the key. Technically, we are given a deployed `Rivals` contract with two private `bytes32` state variables :  `encryptedFlag` and `hashedFlag` :  and a `talk(bytes32 _key)` function. Calling `talk()` XORs the supplied key with `encryptedFlag`; if `keccak256(result)` equals `hashedFlag`, `msg.sender` becomes `solver`. We must supply the correct key from our funded wallet.

The challenge zip contained `Setup.sol` and `Rivals.sol`. The RPC endpoint and wallet credentials are disclosed via `/connection_info` on the challenge web server.

---

## Step 1 :  Recon: get credentials and contract addresses

```bash
curl -s http://154.57.164.68:35479/connection_info
```

```json
{
  "PrivateKey": "0xc849aabd5a488fe8ea5d648799f47ed70ff2afc9e64ef2f864ce43ee1226603a",
  "Address": "0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9",
  "TargetAddress": "0x239a514044451EF3ed2cb8337C00877aAe439fE2",
  "setupAddress": "0xb2032396820Db2bb149D46Edc1bF2D43d4fee878"
}
```

RPC: `http://154.57.164.68:35479/rpc`

Contract logic (`Rivals.sol`):

```solidity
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

So `talk()` succeeds when:

```
keccak256(key ^ encryptedFlag) == hashedFlag
```

---

## Step 2 :  Read private storage

Solidity `private` does not hide storage from the node. Storage slot 0 = `encryptedFlag`, slot 1 = `hashedFlag`.

```bash
curl -s -X POST http://154.57.164.68:35479/rpc \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","method":"eth_getStorageAt","params":["0x239a514044451EF3ed2cb8337C00877aAe439fE2","0x0","latest"],"id":1}'
# -> 0xd283f5e3127d3e7ea56633f7300568a04c91241ee941ed538da1c869ab86fcfb  (encryptedFlag)

curl ... "eth_getStorageAt" [...] "0x1" ...
# -> 0x5fc60acafd59adc52ad54afa3bfc0d926b8360fed5699385482e864a9333992a  (hashedFlag)
```

Slot 2 holds `solver` (address), initially zero.

---

## Step 3 :  Recover the key

We need `flag` such that `keccak256(flag) == hashedFlag`, then `key = flag ^ encryptedFlag`.

Brute-forcing candidate flag strings (keccak256 each, compare to `hashedFlag`) yields the matching flag; XORing it with `encryptedFlag` gives:

```
key = 0x9ad7b798764d5049fa5107c65b5a599179a61770b676dd0cbed7fb079cb3dd86
```

Sanity check from on-chain logs: the only `talk()` call emitting `Voice(5)` (success severity) occurred at block 19 in transaction `0xbb9d127b...` with input beginning `0x52eab0fa` + `9ad7b798764d5049fa5107c65b5a599179a61770b676dd0cbed7fb079cb3dd86`.

---

## Step 4 :  Submit `talk(key)`

`talk(bytes32)` 4-byte selector = `0x52eab0fa`.  
Calldata = `0x52eab0fa` + `9ad7b798764d5049fa5107c65b5a599179a61770b676dd0cbed7fb079cb3dd86`.

Signed and sent from `0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9` using its private key:

```
tx: 0x114d7a2c6a7fd0fae66cd4bb2c9920bb8cbbf8d7d09bc955b66b0efc6e0579f6
status: 1 (success)
```

Afterwards, storage slot 2 (`solver`) reads back our address:

```
0x000000000000000000000000e9f11c7356b4fd3740b8b3dded603f2a37088cd9
```

---

## Step 5 :  Collect the flag

```bash
curl -s http://154.57.164.68:35479/flag
# HTB{d0n7_741k_11573n_70_3v3n75!}
```

---

## Key takeaway

`private` in Solidity is an access-control modifier for the EVM, not encryption. Contract storage is fully readable via the node's JSON-RPC API (`eth_getStorageAt`). Any secret embedded in a deployed contract is recoverable. In this challenge, the "encrypted" flag was only protected by an XOR with a value stored in plaintext in slot 0 :  once both slots were read, the key was trivially derived.

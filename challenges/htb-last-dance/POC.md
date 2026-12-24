# The Last Dance :  HTB Crypto (Very Easy)
## POC.md :  Working Exploit / Solver

### How to run
```bash
# 1. Download the challenge zip from HTB (password: hackthebox)
#    a12c73a6-d720-4634-af51-9dd1fe9edb86.zip

# 2. Extract
unzip -P hackthebox a12c73a6-d720-4634-af51-9dd1fe9edb86.zip

# 3. Run the solver
python3 solve.py
```

### Solver: `solve.py`
```python
#!/usr/bin/env python3
# The Last Dance - HTB Crypto "Very Easy"
# ChaCha20 stream cipher with reused key + nonce (iv).
# C = P XOR keystream; same keystream for message and flag.
# => keystream = C_msg XOR P_msg ; FLAG = C_flag XOR keystream

iv_hex = "c4a66edfe80227b4fa24d431"
ct_msg_hex = ("7aa34395a258f5893e3db1822139b8c1f04cfab9d757b9b9cca57e1df33d093f07c7f06e06bb6293676f9060a838ea138b6bc9f20b08afeb73120506e2ce7b9b9dcd9e4a421584cfaba2481132dfbdf4216e98e3facec9ba199ca3a97641e9ca9782868d0222a1d7c0d3119b867edaf2e72e2a6f7d344df39a14edc39cb6f960944ddac2aaef324827c36cba67dcb76b22119b43881a3f1262752990")
ct_flag_hex = "7d8273ceb459e4d4386df4e32e1aecc1aa7aaafda50cb982f6c62623cf6b29693d86b15457aa76ac7e2eef6cf814ae3a8d39c7"

ct_msg = bytes.fromhex(ct_msg_hex)
ct_flag = bytes.fromhex(ct_flag_hex)

pt_msg = b"Our counter agencies have intercepted your messages and a lot "
pt_msg += b"of your agent's identities have been exposed. In a matter of "
pt_msg += b"days all of them will be captured"

assert len(pt_msg) == len(ct_msg), (len(pt_msg), len(ct_msg))

keystream = bytes(a ^ b for a, b in zip(ct_msg, pt_msg))
flag = bytes(a ^ b for a, b in zip(ct_flag, keystream))

print("nonce (iv):", iv_hex)
print("keystream (first 48B):", keystream[:48].hex())
print("FLAG:", flag.decode())
```

### Output
```
nonce (iv): c4a66edfe80227b4fa24d431
keystream (first 48B): 35d631b5c13780e74a58c3a2405eddaf93259fcaf73fd8cfa985177387587b5c62b7840b629b1bfc121db00dcd4b9972
FLAG: HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}
```

### Why it works
ChaCha20 = XOR with a keystream derived from (key, nonce, counter). Same key + same nonce ⇒ identical keystream for both encryptions. With the full known plaintext (`source.py`), `C_msg XOR P_msg` yields the keystream, which XOR'd with `C_flag` recovers the flag. No key recovery, no brute force :  pure known-plaintext stream-cipher attack.

### Flag
`HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}`

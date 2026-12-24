# The Last Dance :  HTB Crypto (Very Easy)
## RUNBOOK.md :  Operational Guide

### Challenge
HTB "The Last Dance" :  Crypto, Very Easy, 130 XP.
URL: https://app.hackthebox.com/challenges/The%2520Last%2520Dance
Flag: `HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}`

### Delivery
- Download `a12c73a6-d720-4634-af51-9dd1fe9edb86.zip` from the challenge page.
- Zip password: `hackthebox`
- Contents: `crypto_the_last_dance/source.py`, `crypto_the_last_dance/out.txt`

### Vulnerability
ChaCha20 stream cipher encrypts both a known plaintext message and the secret flag using the **same key and same nonce (12-byte `iv`)**:
```python
encrypted_message = encryptMessage(message, key, iv)
encrypted_flag    = encryptMessage(FLAG,      key, iv)
```
ChaCha20 is XOR-based: `C = P XOR keystream`. Reusing key+nonce reuses the keystream, so:
```
keystream = C_message XOR P_message       (known plaintext!)
FLAG      = C_flag XOR keystream
          = C_flag XOR C_message XOR P_message
```

### Execution
1. Extract the zip with password `hackthebox`.
2. Read `out.txt` :  three lines: `iv.hex()`, `encrypted_message.hex()`, `encrypted_flag.hex()`.
3. Recover the known plaintext `P_message` from `source.py`.
4. XOR `C_message` with `P_message` to get the keystream.
5. XOR `C_flag` with the keystream to recover the flag.

Solver: `POC.md` / `solve.py` (pure Python, no dependencies).

### Verification
```
$ python3 solve.py
nonce (iv): c4a66edfe80227b4fa24d431
keystream (first 48B): 35d631b5c13780e74a58c3a2405eddaf93259fcaf73fd8cfa985177387587b5c62b7840b629b1bfc121db00dcd4b9972
FLAG: HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}
```

### Remediation (defensive note)
Never reuse a (key, nonce) pair with a stream cipher or AEAD mode. Use XChaCha20-Poly1305 or AES-GCM-SIV (nonce-misuse-resistant), or generate a fresh random nonce per message and transmit it alongside the ciphertext. Reused nonce + known plaintext = full keystream recovery and decryption of all messages under that key.

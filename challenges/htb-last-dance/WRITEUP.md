# The Last Dance :  HTB Crypto (Very Easy)
## WRITEUP.md :  Technical Deep-Dive

### Challenge scenario
Intercepted enemy agency communications encrypted with ChaCha20. We have the encryption source (`source.py`) and the output (`out.txt`) containing the nonce, a known-plaintext ciphertext, and the flag ciphertext. Goal: decrypt the flag.

### Files (from `a12c73a6-d720-4634-af51-9dd1fe9edb86.zip`, password `hackthebox`)
- `crypto_the_last_dance/source.py` :  encryption script
- `crypto_the_last_dance/out.txt` :  nonce + two ciphertexts

### source.py analysis
```python
from Crypto.Cipher import ChaCha20
from secret import FLAG
import os

def encryptMessage(message, key, nonce):
    cipher = ChaCha20.new(key=key, nonce=iv)   # NOTE: uses `iv`, param named `nonce`
    ciphertext = cipher.encrypt(message)
    return ciphertext

if __name__ == "__main__":
    message = b"Our counter agencies have intercepted your messages and a lot "
    message += b"of your agent's identities have been exposed. In a matter of "
    message += b"days all of them will be captured"

    key, iv = os.urandom(32), os.urandom(12)

    encrypted_message = encryptMessage(message, key, iv)
    encrypted_flag = encryptMessage(FLAG, key, iv)

    data = iv.hex() + "\n" + encrypted_message.hex() + "\n" + encrypted_flag.hex()
```

Key observations:
1. ChaCha20 with a 32-byte key and 12-byte nonce (`iv`).
2. **Same `key` and same `iv`** used to encrypt both `message` and `FLAG`.
3. `out.txt` format: `<iv.hex()>\n<encrypted_message.hex()>\n<encrypted_flag.hex()>`

### out.txt contents
```
iv               = c4a66edfe80227b4fa24d431
C_message        = 7aa34395...990   (240 bytes)
C_flag           = 7d8273ceb459e4d4386df4e32e1aecc1aa7aaafda50cb982f6c62623cf6b29693d86b15457aa76ac7e2eef6cf814ae3a8d39c7   (64 bytes)
```

### Cryptanalysis
ChaCha20 is a stream cipher: `C = P XOR KS(K, nonce, counter)`. Encrypting two plaintexts under the same key and nonce produces the **same keystream**:

```
C_message = P_message XOR KS
C_flag    = P_flag    XOR KS
```

We know `P_message` in full from `source.py`, so we recover the keystream:
```
KS = C_message XOR P_message
```

Then decrypt the flag:
```
P_flag = C_flag XOR KS
       = C_flag XOR C_message XOR P_message
```

This is a classic known-plaintext attack on nonce-reused stream encryption :  the same root cause as AES-GCM nonce reuse (keystream/tag key recovery via XOR of ciphertexts covered in the offensive-crypto-attacks methodology).

### Solver (`POC.md` / `solve.py`)
Pure Python, zero dependencies :  stream-cipher XOR only, no ChaCha20 implementation needed:

```python
ct_msg  = bytes.fromhex(<line2>)
ct_flag = bytes.fromhex(<line3>)
pt_msg  = b"Our counter ... will be captured"   # from source.py

keystream = bytes(a ^ b for a, b in zip(ct_msg, pt_msg))
flag      = bytes(a ^ b for a, b in zip(ct_flag, keystream))
```

Length check: `len(pt_msg) == len(ct_msg)` (240 bytes), so the keystream is fully recovered over the flag's length.

### Execution and result
```
$ python3 solve.py
nonce (iv): c4a66edfe80227b4fa24d431
keystream (first 48B): 35d631b5c13780e74a58c3a2405eddaf93259fcaf73fd8cfa985177387587b5c62b7840b629b1bfc121db00dcd4b9972
FLAG: HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}
```

### Flag
`HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}` :  "understanding stream ciphers is simple as that"

### Lessons / remediation
- Never reuse a (key, nonce) pair with a stream cipher or AEAD mode.
- Use XChaCha20-Poly1305 / AES-GCM-SIV (nonce-misuse-resistant) or random per-message nonces.
- Always prefer authenticated encryption; unauthenticated stream ciphers are malleable and trivially broken under nonce reuse with any known plaintext.

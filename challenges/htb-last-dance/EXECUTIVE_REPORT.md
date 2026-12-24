# The Last Dance :  HTB Crypto (Very Easy)
## EXECUTIVE_REPORT.md :  Management Summary

### Challenge overview
- **Name:** The Last Dance
- **Category:** Cryptography
- **Difficulty:** Very Easy (4.8★, 172 ratings)
- **XP reward:** 130
- **Flag:** `HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}`

### Finding
The enemy agency's "secret communications" tool encrypts messages with ChaCha20 using a randomly generated 32-byte key and 12-byte nonce, but **reuses the same key and nonce for every encryption**, including the flag. Because ChaCha20 is a stream cipher (ciphertext = plaintext XOR keystream), reusing the key+nonce pair reuses the keystream. One known plaintext/ciphertext pair completely exposes the keystream, which then decrypts every other message encrypted under the same key :  including the flag.

### Root cause
Developer error in `crypto_the_last_dance/source.py`: `os.urandom(32)` / `os.urandom(12)` generate fresh key and nonce, but both are reused across `encryptMessage(message, key, iv)` and `encryptMessage(FLAG, key, iv)` in the same run.

### Impact
Full decryption of the flag with a trivial known-plaintext attack; no brute force, no key recovery needed. Any system reusing a stream-cipher or AEAD nonce under a fixed key is equally broken: one known plaintext exposes all past and future ciphertexts under that key.

### Evidence
`out.txt` contains:
- Line 1: nonce (`iv`) hex: `c4a66edfe80227b4fa24d431`
- Line 2: known message ciphertext (hex)
- Line 3: flag ciphertext (hex)

`source.py` confirms the known plaintext:
`"Our counter agencies have intercepted your messages and a lot of your agent's identities have been exposed. In a matter of days all of them will be captured"`

### Remediation
- Generate a fresh nonce per message (or use a nonce-misuse-resistant construction such as XChaCha20-Poly1305 / AES-GCM-SIV).
- Never reuse a (key, nonce) pair with ChaCha20 or any stream/XOR-based cipher.
- Prefer authenticated encryption (ChaCha20-Poly1305, AES-GCM) over unauthenticated stream encryption.

### Resolution
Flag recovered and submitted: `HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}`

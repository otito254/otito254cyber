# WRITEUP :  Rhome (HTB Crypto, Easy)

## 1. Recon / files
Downloaded `a12c7355-a656-4954-9af0-97790d4abb55.zip` (password `hackthebox`). Extracted to `crypto_rhome/` containing a single file `server.py`.

## 2. The source
```python
from Crypto.Util.number import isPrime, long_to_bytes, getPrime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from random import randint
from hashlib import sha256
from secret import FLAG

class DH:
    def __init__(self):
        self.gen_params()

    def gen_params(self):
        self.r = getPrime(512)
        while True:
            self.q = getPrime(42)
            self.p = (2 * self.q * self.r) + 1
            if isPrime(self.p):
                break
        while True:
            self.h = getPrime(42)
            self.g = pow(self.h, 2 * self.r, self.p)
            if self.g != 1:
                break
        self.a = randint(2, self.p - 2)
        self.b = randint(2, self.p - 2)
        self.A, self.B = pow(self.g, self.a, self.p), pow(self.g, self.b, self.p)
        self.ss = pow(self.A, self.b, self.p)

    def encrypt(self, flag_part):
        key = sha256(long_to_bytes(self.ss)).digest()[:16]
        cipher = AES.new(key, AES.MODE_ECB)
        ct = cipher.encrypt(pad(flag_part, 16)).hex()
        return f"encrypted = {ct}"

    def get_params(self):
        return f"p = {self.p}\ng = {self.g}\nA = {self.A}\nB = {self.B}"
```

Menu: `1` params, `2` reset (new instance), `3` encrypted flag.

## 3. Analysis
- `p = 2*q*r + 1`, with `r` a 512-bit prime and **`q` a 42-bit prime**. So `p-1 = 2*q*r`.
- `h` is a 42-bit prime; `g = h^(2r) mod p`.
- The order of `g` divides `p-1 / gcd(p-1, 2r) = q` (since `order(h) | 2qr`). With `g != 1` and `q` prime, **`order(g) = q`**.
- Therefore `A = g^a`, `B = g^b`, and `ss = g^(ab)` all lie in a subgroup of order `q ≈ 2^42`.

This is the flaw: a 42-bit group order makes the discrete log trivial.

## 4. Attack
1. Get `p, g, A, B` (option 1) and the ciphertext (option 3) from the **same** instance.
2. Factor `p-1 = 2*q*r` to isolate the 42-bit prime `q` (Pollard rho / trial). Verify `pow(g, q, p) == 1`.
3. Solve `A = g^a mod p` in the subgroup of order `q` with **baby-step giant-step** (m ≈ sqrt(q) ≈ 2^21). Recover `a`.
4. Compute `ss = B^a mod p = g^(ab)`.
5. Key = `sha256(long_to_bytes(ss)).digest()[:16]`; AES-ECB decrypt the hex ciphertext and unpad.

BSGS cost: ~2^21 baby steps + ~2^21 giant steps, ~5 seconds.

## 5. Result
`a = 787286004386` (example run), `ss = B^a`, key derived, decryption yields:

```
HTB{945dc7a40d80072c42dd8657e210ef81}
```

## 6. Reproduction
```bash
unzip -P hackthebox a12c7355-a656-4954-9af0-97790d4abb55.zip -d crypto_rhome
# update HOST/PORT in solve.py to the live instance
python3 solve.py
```

See `POC.md` for the full solver and `RUNBOOK.md` for operational notes.

# Embryonic Plant :  POC.md
## Proof of Concept / Working Solver

Recovers the RSA private key from the leaked LCG outputs and decrypts the AES-ECB flag.

### 1. Get the challenge parameters
```bash
nc 154.57.164.71 41402 > out.txt
cat out.txt
# n = 1742243048381923380403677804900903895757476505613790363837305084387418832464316849570931627907372032645799521980489774414743978880999079134805253553503103414221690908978785736121577530144451454816713181712072493162579880695859863908431442273767395823841167142585841067168734972294675712524631421896734246949176280593780265173915282684788332442112334846565801023450349062593409366111958348087999572287237120662098228148559765382785340867613036256875056811965836695051836737973172417915641652804077012823141064709173431442596899192677327524992777049834452858159205949370556888828842921234057398092088778724855156612249523550946949163766953651208683874625983924303799342951379840822913366590292453
# s = [1285526023851269122082253268164952734933551122353702318378085509697731042467333561897524868428552270451078380507624884507687502253775332811438778382274854526264192939295818881564959351465802257975204350210057167680425599994402932259, ...]
# enc_flag = 738972006c92de768b12aab1a80305e4db7e0455ada14288ca2ee60af4abc3eb2f976898f77b99f81e11842488b08b33
```

`out.txt` contains the full `s` list; the solver parses it.

### 2. Solver (`solve.py`)
```python
#!/usr/bin/env python3
"""Embryonic Plant (HTB crypto, Easy) - solver.

s_i = (p*s_{i-1} + q) mod r, with p,q < r and r | n = p*q*r.
d_i = s_i - s_{i-1} satisfies d_i = p*d_{i-1} (mod r), so
r | d_i^2 - d_{i+1}*d_{i-1}; gcd of two such gives r. Then
p = d_2*d_1^{-1} mod r, q = s_3 - p*s_2 mod r (both < r, so exact).
phi = (p-1)(q-1)(r-1), d = e^-1 mod phi, key = sha256(long_to_bytes(d)).
"""
import json
import re
import sys
from math import gcd
from hashlib import sha256

from Crypto.Cipher import AES
from Crypto.Util.number import inverse, long_to_bytes
from Crypto.Util.Padding import unpad

E = 0x10001


def recover(n, s):
    assert len(s) == 5, "need 5 outputs"
    d = [s[i] - s[i - 1] for i in range(1, len(s))]  # d[0]=d1 .. d[3]=d4

    # r | d_i^2 - d_{i+1}*d_{i-1} for i = 1, 2 (1-indexed)
    A = d[1] ** 2 - d[2] * d[0]
    B = d[2] ** 2 - d[3] * d[1]
    r = gcd(gcd(abs(A), abs(B)), n)
    assert r > 1 and n % r == 0, "failed to isolate r"

    # p, q are < r, so solving mod r yields the exact values
    for i in range(len(d) - 1):
        try:
            p = (d[i + 1] * inverse(d[i], r)) % r
        except ValueError:
            continue  # d[i] not invertible mod r, try another index
        q = (s[i + 2] - p * s[i + 1]) % r
        if p * q * r == n:
            return p, q, r
    raise SystemExit("failed to recover p and q")


def decrypt(n, s, enc_flag_hex):
    p, q, r = recover(n, s)
    phi = (p - 1) * (q - 1) * (r - 1)
    d = inverse(E, phi)
    assert (E * d) % phi == 1
    key = sha256(long_to_bytes(d)).digest()
    pt = unpad(AES.new(key, AES.MODE_ECB).decrypt(bytes.fromhex(enc_flag_hex)), 16)
    return pt.decode()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--replay":
        txt = open(sys.argv[2]).read()
        n = int(re.search(r"n = (\d+)", txt).group(1))
        s = [int(x) for x in re.search(r"s = \[(.*?)\]", txt, re.S).group(1).split(",")]
        enc = re.search(r"enc_flag = (\w+)", txt).group(1)
    else:
        n = int(input("n = "))
        s = [int(x) for x in input("s = ").strip("[]").split(",")]
        enc = input("enc_flag = ").strip()

    print(decrypt(n, s, enc))
```

### 3. Run
```bash
python3 solve.py --replay out.txt
```

Expected output:
```
HTB{baae20bc00ee226553b3af3efccb724d}
```

### 4. Equivalent manual check (without the solver)
```python
# after computing p, q, r in any tool:
phi = (p-1)*(q-1)*(r-1)
d   = pow(0x10001, -1, phi)          # Python 3.8+
key = hashlib.sha256(d.to_bytes((d.bit_length()+7)//8, 'big')).digest()
pt  = AES.new(key, AES.MODE_ECB).decrypt(bytes.fromhex(enc_flag))
print(unpad(pt, 16))
```

### 5. Verification performed
- `p*q*r == n` → True (confirms the three primes are exact)
- `(E*d) % phi == 1` → True
- PKCS#7 unpad succeeded; plaintext begins `HTB{`
- Two independent `nc` sessions produced the identical flag
- Solver re-run on a re-downloaded/re-connected parameter set → same flag

### 6. Files
- `solve.py` :  this solver
- `out.txt` :  captured challenge output (n, s, enc_flag)

# POC :  RSAisEasy solver

```python
#!/usr/bin/env python3
from math import gcd
from Crypto.Util.number import long_to_bytes

# Values from output.txt
n1 = 101302608234750530215072272904674037076286246679691423280860345380727387460347553585319149306846617895151397345134725469568034944362725840889803514170441153452816738520513986621545456486260186057658467757935510362350710672577390455772286945685838373154626020209228183673388592030449624410459900545470481715269
c1 = 925068935889795487947906725424612884129028132481160647118084811128652466896917408163630929332068410823690157639892650014064  # placeholder; use real from file
# (Use the full values parsed from output.txt in practice.)

e = 0x10001

# X = (n1 * E) + n2
X = 60161320473404487451038212271938836942470445444544085695521274773385664678741773053464576187179460775579456992616022685637749251925239193467164767078787448370229249835857395035990165677642135389614863990  # truncated here; load from file

# Better: parse output.txt directly
def parse(path):
    d = {}
    for line in open(path):
        if ':' in line:
            k, v = line.split(':', 1)
            d[k.strip()] = int(v.strip())
    return d

d = parse('output.txt')
n1, c1, c2, X = d['n1'], d['c1'], d['c2'], d['(n1 * E) + n2']

q = gcd(n1, X)
p = n1 // q
n2 = X % n1
assert n2 % q == 0
z = n2 // q
assert p * q == n1 and q * z == n2

phi1 = (p - 1) * (q - 1)
phi2 = (q - 1) * (z - 1)
m1 = pow(c1, pow(e, -1, phi1), n1)
m2 = pow(c2, pow(e, -1, phi2), n2)

flag = long_to_bytes(m1) + long_to_bytes(m2)
print(flag.decode())
```

## Run
```bash
cd /home/scop/.hermes/cache/scratch/rsaeasy
python3 solve.py
# -> HTB{1_m1ght_h4v3_m3ss3d_uP_jU$t_4_l1ttle_b1t?}
```
EOF
echo done
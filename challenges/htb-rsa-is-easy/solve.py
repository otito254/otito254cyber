#!/usr/bin/env python3
from math import gcd
from Crypto.Util.number import long_to_bytes

def parse(path):
    d = {}
    for line in open(path):
        if ':' in line:
            k, v = line.split(':', 1)
            d[k.strip()] = int(v.strip())
    return d

d = parse('/home/scop/.hermes/cache/scratch/rsaeasy/output.txt')
n1, c1, c2, X = d['n1'], d['c1'], d['c2'], d['(n1 * E) + n2']

q = gcd(n1, X)
p = n1 // q
n2 = X % n1
assert n2 % q == 0
z = n2 // q
assert p * q == n1 and q * z == n2

e = 0x10001
phi1 = (p - 1) * (q - 1)
phi2 = (q - 1) * (z - 1)
m1 = pow(c1, pow(e, -1, phi1), n1)
m2 = pow(c2, pow(e, -1, phi2), n2)

flag = long_to_bytes(m1) + long_to_bytes(m2)
print(flag.decode())
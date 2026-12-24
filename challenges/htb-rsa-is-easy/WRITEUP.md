# WRITEUP :  RSAisEasy

## Challenge
HTB crypto challenge "RSAisEasy". Given `RSAisEasy.py` and `output.txt`. Two flags encrypted under two RSA moduli sharing a prime factor; the second modulus is hidden inside `(n1*E)+n2`.

## Given
```
n1 = p*q
n2 = q*z
c1 = flag1^e mod n1
c2 = flag2^e mod n2
X  = n1*E + n2   (E = 69 random bytes)
e  = 0x10001
```

## Weakness
Classic **common-factor (shared prime) attack**. Because `n1` and `n2` share `q`, `gcd(n1, n2) = q` splits both moduli. The twist is that `n2` is not given directly :  only `X = n1*E + n2`. But `n1*E` is a multiple of `n1`, so:
```
gcd(n1, X) = gcd(n1, n1*E + n2) = gcd(n1, n2) = q
```
The random mask `E` provides no protection against this.

## Recovery steps
1. `q = gcd(n1, X)` (512-bit prime).
2. `p = n1 // q`.
3. `n2 = X % n1` (divisible by `q`, confirming `n2 < n1` here); `z = n2 // q`.
4. `phi1 = (p-1)(q-1)`; `d1 = e^{-1} mod phi1`; `m1 = pow(c1, d1, n1)`.
5. `phi2 = (q-1)(z-1)`; `d2 = e^{-1} mod phi2`; `m2 = pow(c2, d2, n2)`.
6. `flag = long_to_bytes(m1) + long_to_bytes(m2)`.

## Why the mask failed
Multiplying `n2` by/adding it to a multiple of `n1` preserves the GCD with `n1`: `gcd(n1, n1*E + n2) = gcd(n1, n2)`. Any linear combination `a*n1 + n2` leaks `gcd(n1,n2)`.

## Flag
`HTB{1_m1ght_h4v3_m3ss3d_uP_jU$t_4_l1ttle_b1t?}`
EOF
echo done
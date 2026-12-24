# Writeup :  APKey

## Approach
Reverse-engineered the APK. `MainActivity` checks username == `admin` and MD5(password) == `a2a3d412e92d896134d9c9126d756f`. On success it toasts `b.a(g.a())`.

`b.a()` builds an AES key from charAt positions of helper classes `a`..`i`, uses AES/ECB/PKCS5Padding, and decrypts base64 ciphertext `g.a()`. Reproducing in Python yields the flag.

## Flag
`HTB{m0r3_0bfusc4t1on_w0uld_n0t_hurt}`

# Writeup :  Protein Cookies

## Challenge
HTB "Protein Cookies" (Easy). Web/crypto. Portal gates `/program` behind a cookie-based login.

## Source Analysis
`models.py` defines a `session` class:
- `create(username, logged_in='True')` builds `username={}&isLoggedIn={}` then `crypto_segment = sha512(secret + payload)` (base64-encoded hex).
- Cookie = `base64(payload).base64(hexdigest)`.
- `validate_login` splits on `.`, checks `integrity`, parses payload, returns True if last `isLoggedIn == 'True'`.
- `secret = os.urandom(16)` (16 bytes, unknown to attacker).

`util.py` `verify_login` redirects to `/login` if validation fails. `/program` sends `flag.pdf`.

Registrations closed; only guest cookie issued. Need to become "logged in".

## Attack: SHA-512 Length Extension
Given `H = SHA512(secret || M)` and lengths, compute `SHA512(secret || M || pad || S)` for chosen S. Here M = `username=guest&isLoggedIn=False`, S = `&isLoggedIn=True`. Because `parse_qs` keeps the last value for a repeated key, the trailing `isLoggedIn=True` wins.

## Exploitation
1. Obtain guest cookie from `/`.
2. `hashpumpy.hashpump(hexdigest, M, b"&isLoggedIn=True", 16)` → (new_hex, new_msg).
3. Re-encode and send as `login_info`.
4. GET `/program` → PDF containing flag.

## Flag
`HTB{l1ght_w31ght_b4b3h!}`
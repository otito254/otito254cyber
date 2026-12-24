# Executive Report :  Protein Cookies

## Summary
The Swole Eagle gym portal gated its workout program behind a login cookie. The cookie's integrity check used a raw SHA-512 hash over `secret || payload` instead of an HMAC, allowing a length-extension forgery that flipped `isLoggedIn` to `True` without knowing the secret.

## Impact
Any unauthenticated visitor could forge a valid "logged-in" cookie and download the protected program (flag.pdf). Authentication was fully bypassable.

## Root Cause
Use of `hashlib.sha512(secret + payload)` as a MAC. SHA-512 is vulnerable to length extension: an attacker who knows the message and its hash can compute the hash of `message || padding || suffix` for an attacker-chosen suffix, given only the secret length.

## Remediation
- Replace with HMAC-SHA512 (or authenticated encryption) for cookie integrity.
- Or sign cookies with a proper MAC (e.g., Flask's `itsdangerous` `URLSafeTimedSerializer`).
- Keep session state server-side; do not trust client-supplied `isLoggedIn`.

## Result
Flag recovered: `HTB{l1ght_w31ght_b4b3h!}`.
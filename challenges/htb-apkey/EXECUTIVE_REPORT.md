# Executive Report :  APKey

## Summary
APKey is an Android application that gates a secret key behind a username/password check. The secret is embedded in the app and decrypted at runtime with a hard-coded AES key derived from obfuscated string fragments. No network or backend is involved.

## Impact
Anyone with the APK can recover the flag/key offline; credentials are not meaningfully protected. The MD5 password check and embedded key material provide only obfuscation, not security.

## Recommendation
Move secret material and verification to a trusted backend; remove hard-coded keys and use authenticated APIs. Treat client-side checks as UX only.

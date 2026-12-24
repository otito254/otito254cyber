# RUNBOOK :  APKey (HTB Challenge)

## Objective
Recover the hidden key (flag) from the Android APK `APKey.apk`.

## Environment
- Parrot OS, tools: unzip, baksmali, python3, pycryptodome

## Steps
1. Extract zip (password `hackthebox`):
   `unzip -P hackthebox a12c738d-36f8-4c14-863a-e6c3bc924bdf.zip -d htb-apkey`
2. Unzip APK:
   `unzip -o APKey.apk -d extracted`
3. Disassemble DEX:
   `baksmali d extracted/classes.dex -o smali`
4. Inspect `smali/com/example/apkey/MainActivity\$a.smali`:
   - Username must equal `admin`.
   - MD5(password) must equal `a2a3d412e92d896134d9c9126d756f`.
   - On success, shows `b.a(g.a())` as a Toast.
5. Inspect `smali/c/b/a/b.smali` (decrypt routine) and helpers `a`..`i`:
   - Cipher algorithm = `g.b()` = `"AES"` (AES/ECB/PKCS5Padding).
   - Key built from charAt indices of helper strings.
   - Ciphertext = `g.a()`.
6. Reproduce decryption in Python (see POC.md) → flag.

## Flag
`HTB{m0r3_0bfusc4t1on_w0uld_n0t_hurt}`

# HTB Jigsaw :  Executive Report

## Summary
- **Challenge:** Jigsaw (Mobile Reverse Engineering)
- **Platform:** Hack The Box
- **Difficulty / XP:** Easy (4.8★) / 260 XP
- **Result:** SOLVED
- **Flag:** `HTB{It's_great_to_puzzle_the_pieces}` (verified by full decryption)

## What was done
The challenge deliverable was an Android APK (`Jigsaw.apk`, 42.6 MB), a Flutter application. The flag is not stored in plaintext; it is split into fragments across the Dart, Kotlin, and native layers, then reassembled and protected with AES-256-CBC encryption.

### Recovery approach
1. **Extracted the APK** from the challenge zip (password `hackthebox`) and unpacked it.
2. **Identified the Flutter stack:** Dart bytecode in `kernel_blob.bin`, native library `libmenascyber.so` (arm64-v8a).
3. **Reversed the native library** with Python `capstone` (system `objdump`/`gdb` lack AArch64 support). Recovered `randFunc1` (rotate-right-8) and `randFunc2` (`dst[i] = rotR8(src[i]^key[i], 3)`), plus `partthree_1`/`partthree_2` which write key and IV material into `.bss`.
4. **Decompiled the Kotlin layer** with `jadx` (v1.5.7, downloaded since it was not preinstalled). Recovered `piecesOf.tB`, `AESService` (MethodChannel `'parttwo'`), `AESNativeLib` (FFI to `partthree_1`/`partthree_2`), and `AESCombinedService.getflag()`.
5. **Recovered the Dart assembly logic** from `flag.dart` (embedded as readable text in `kernel_blob.bin`): an `encrypt`-package AES-256-CBC decryption of a base64-encoded flag, using a key and IV built from the three parts.
6. **Assembled the AES key/IV** and decrypted:
   - `combinedKey = partone.key[:8] + parttwo.key[:8] + partthreeKey[:16]` (32 bytes)
   - `combinedIV  = partone.iv[:4]  + parttwo.iv[:4]  + partthreeIV[:8]`      (16 bytes)
   - Plaintext: `HTB{It's_great_to_puzzle_the_pieces}`

## Key finding
The flag is assembled as `partone + parttwo + partthree` fragments and encrypted with AES-256-CBC. A subtle implementation detail blocked early progress: Kotlin's byte rotation uses **signed** bytes, so a naïve unsigned rotate reproduces the wrong `parttwo` fragment and decryption fails. Correcting this yielded the flag.

## Deliverables
- `/home/scop/Documents/htb-portfolio/challenges/htb-jigsaw/solve.py` :  working solver
- `RUNBOOK.md` :  operational reproduction steps
- `WRITEUP.md` :  technical deep-dive
- `POC.md` :  solver documentation

## Recommendation (defensive)
This is a CTF-style obfuscation exercise, not a production vulnerability. The defensive takeaway: secrets split across language boundaries (Dart ↔ Kotlin ↔ native) and encrypted with static, recoverable key material can be fully reconstructed by a reverse engineer. Store no hardcoded key fragments; use proper key management and runtime protection for mobile secrets.

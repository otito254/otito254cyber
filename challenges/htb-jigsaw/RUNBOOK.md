# HTB Jigsaw :  Runbook (Operational Guide)

## Challenge
- **Name:** Jigsaw
- **Platform:** Hack The Box (Mobile / Reverse Engineering)
- **URL:** https://app.hackthebox.com/challenges/Jigsaw
- **Difficulty:** Easy (4.8★), 260 XP
- **Flag:** `HTB{It's_great_to_puzzle_the_pieces}` :  VERIFIED by decryption

## Deliverable
Recover the `HTB{...}` flag from the Android APK (`Jigsaw.apk`), a Flutter application whose secret is split across Dart/Kotlin/native pieces and reassembled via AES-CBC decryption.

## Environment
- Host: Parrot OS (Parrot Security 7.4), Python 3.13.5, `pycryptodome` available
- Work dir: `/home/scop/.hermes/cache/scratch/htb-jigsaw/`
- Portfolio/docs: `/home/scop/Documents/htb-portfolio/challenges/htb-jigsaw/`
- Tools used: `unzip`, `strings`, `readelf`, `jadx` (v1.5.7), `capstone` (Python), `pycryptodome`
- No `apktool`/`jadx`/`dart` SDK preinstalled :  `jadx` was downloaded from GitHub and run locally.

## Files of interest
| Path | Role |
|------|------|
| `.../mobile_jigsaw/Jigsaw.apk` | Extracted APK (42.6 MB) |
| `.../mobile_jigsaw/apk_extract/` | Full APK extraction |
| `.../lib/arm64-v8a/libmenascyber.so` | Native lib: `randFunc1`, `randFunc2`, `partthree_1` (`getAESKey`), `partthree_2` (`getAESIV`) |
| `.../classes3.dex` | Kotlin: `piecesOf`, `AESService`, `AESNativeLib`, `AESCombinedService` |
| `kernel_blob.bin` | Dart: `flag.dart` (`Finally.decryptFlag`), `main.dart`, `services.dart` |
| `solve.py` | Working solver (this runbook's reference implementation) |

## Step-by-step (reproduce)

### 1. Extract the challenge APK
```
unzip -P hackthebox a12c7374-ab5f-4243-b43c-35247d3bbaf4.zip
# -> mobile_jigsaw/Jigsaw.apk
unzip -o Jigsaw.apk -d apk_extract
```
The APK zip password is `hackthebox` (provided on the HTB page).

### 2. Confirm it is a Flutter app
- `lib/` contains `libmenascyber.so` for arm64-v8a/armeabi-v7a/x86/x86_64.
- `assets/flutter_assets/kernel_blob.bin` holds the Dart VM snapshot (41 MB).
- Package: `com.example.menascyber`, activity `MainActivity`.

### 3. Reverse the native library (`libmenascyber.so`)
Symbols (arm64-v8a): `randFunc1` (0x7a0), `randFunc2` (0x7d8), `partthree_1` (0x864), `partthree_2` (0x8a4).
- `randFunc1(c, j)` = rotate-right-8 of `c` by `j`.
- `randFunc2(src, dst, key, m)` = `dst[i] = rotR8(src[i] ^ key[i], 3)` for `i in [0, m)`.
- `partthree_1()` → writes `randFunc2(rodata[0:32], rodata[0x40:0x60], 32)` into `.bss@0x2b60`, returns pointer → **AES key part (32 B)**.
- `partthree_2()` → writes `randFunc2(rodata[0x20:0x30], rodata[0x30:0x40], 16)` into `.bss@0x2b80`, returns pointer → **AES IV part (16 B)**.
- `.rodata` is at file offset `0x588`, size `0x60`. `.bss` is at vaddr `0x2b60` (48 zeroed bytes), writable :  confirmed via `readelf -l`.

> Note: disassemble with Python `capstone` (system `objdump`/`gdb` cannot decode AArch64 on this host).

### 4. Decompile the Kotlin (`classes3.dex` via jadx)
```
jadx -d jadx_out Jigsaw.apk
```
Key classes:
- `piecesOf` :  `tB(i,p)` = `rotR8(i[k] ^ p[k%len], 3)` using **Kotlin signed-byte** `rR` (critical: signed `>>` differs from unsigned for high-bit bytes). `parttwo_1 = tB(oB1,xP1)` (32 B), `parttwo_2 = tB(oB2,xP2)` (16 B).
- `AESService` :  `MethodChannel('parttwo')`, `getparttwo()` returns `{"key": parttwo_1[:18], "iv": parttwo_2[:7]}`.
- `AESNativeLib` :  `DynamicLibrary.open('libmenascyber.so')`; `getAESKey()` = `partthree_1` (32 B via `asTypedList(32)`), `getAESIV()` = `partthree_2` (16 B).
- `AESCombinedService` :  `partone()` shuffles hardcoded material; `getflag()` assembles:
  - `combinedKey = partone.key[:8] + parttwo.key[:8] + partthreeKey[:16]` (8+8+16 = **32 B**, AES-256)
  - `combinedIV  = partone.iv[:4]  + parttwo.iv[:4]  + partthreeIV[:8]`      (4+4+8  = **16 B**, CBC IV)

### 5. Read the Dart (`kernel_blob.bin` → flag.dart)
The app source is embedded as readable text in `kernel_blob.bin` (`file:///C:/Users/biruk/dev/menascyber/menascyber/lib/flag.dart`).
- `_encryptedFlagBase64 = 'aZ/KF0GsnN81j5XStQyKz3vXtktTVN5zFqy5lwTmub6fx5w70c+p08O0OWcn/9nh'`
- `decryptFlag()` builds `encrypt.Key(key)`, `encrypt.IV(iv)`, `Encrypter(AES(key, mode: AESMode.cbc))`, and `decrypt(Encrypted.fromBase64(_encryptedFlagBase64), iv)`.
- `partone()`: `_hardcodedKey = [(i+1)%256 for i in 0..31]` → `[1..32]`; `_hardcodedIV = [(i+10)%256 for i in 0..15]` → `[10..25]`; shuffled by `_deterministicShuffle(list, shift)` = `list[(i+shift)%len]` (key shift 5, IV shift 3).

### 6. Assemble and decrypt (see `solve.py`)
- `partone.key[:8]`   = `060708090a0b0c0d`
- `parttwo.key[:8]`   = `47caf2f3f1acf8ef`  (from signed `tB`)
- `partthreeKey[:16]` = `0b4dcfd15355d6d85b5ddfc14345c6c8`
- `combinedKey` (32 B) = `060708090a0b0c0d47caf2f3f1acf8ef0b4dcfd15355d6d85b5ddfc14345c6c8`
- `combinedIV` (16 B)  = `0d0e0f10f745c7c95751d3dd5f59dac4`
- `AES-256-CBC(decrypt, combinedKey, combinedIV, base64-decoded flag)` →
  `HTB{It's_great_to_puzzle_the_pieces}`

## Critical implementation detail
Kotlin's `rR(byte v, int c)` = `(byte)((v >> c) | (v << (8 - c)))` uses **signed** `byte` with arithmetic `>>`. A naïve unsigned rotate produces wrong `parttwo_1`/`parttwo_2` and the decryption fails. Replicate the signed semantics to reproduce the key.

## Verification
`solve.py` prints `b"HTB{It's_great_to_puzzle_the_pieces}"`. Plaintext is valid English `HTB{...}` :  flag confirmed.

## Submitting
Enter `HTB{It's_great_to_puzzle_the_pieces}` in the HTB "Submit challenge Flag" field for the Jigsaw challenge.

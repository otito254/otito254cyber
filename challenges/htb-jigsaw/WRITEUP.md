# HTB Jigsaw :  Writeup (Technical Deep-Dive)

## Challenge overview
- **Name:** Jigsaw | **Platform:** Hack The Box | **Category:** Mobile / Reverse Engineering
- **Difficulty:** Easy (4.8★), 260 XP | **Flag:** `HTB{It's_great_to_puzzle_the_pieces}`
- **Deliverable:** `Jigsaw.apk` (42.6 MB), a Flutter app; secret split into fragments and reassembled via AES-256-CBC.

## Toolchain
Host: Parrot OS 7.4, Python 3.13.5. `apktool`/`jadx`/`dart` were NOT preinstalled. `jadx` v1.5.7 was downloaded from GitHub and used to decompile the DEX. Python `capstone` was used for AArch64 disassembly (system `objdump`/`gdb` cannot decode AArch64). `pycryptodome` provided AES.

## 1. APK extraction
```
unzip -P hackthebox a12c7374-ab5f-4243-b43c-35247d3bbaf4.zip   # -> mobile_jigsaw/Jigsaw.apk
unzip -o Jigsaw.apk -d apk_extract
```
Package `com.example.menascyber`, launcher `MainActivity`. Flutter app: `lib/libmenascyber.so` present for all 4 ABIs; `assets/flutter_assets/kernel_blob.bin` (41 MB) holds the Dart snapshot.

## 2. Native layer :  `libmenascyber.so` (arm64-v8a)

`readelf -l` confirms vaddr == file offset for the executable segment and `.bss` at vaddr `0x2b60` (48 zeroed, writable bytes).

Symbol table: `randFunc1` (0x7a0), `randFunc2` (0x7d8), `partthree_1` (0x864), `partthree_2` (0x8a4). `.rodata` at file offset `0x588`, size `0x60`.

### randFunc1 (0x7a0)
`rotR8(c, j)` = rotate-right-8 of `c` by `j`.

### randFunc2 (0x7d8)
`dst[i] = rotR8(src[i] ^ key[i], 3)` for `i in [0, m)` :  i.e. XOR then rotate-right by 3.

### partthree_1 (0x864) :  returns AES key material
Calls `randFunc2(src=rodata+0x00, dst=.bss@0x2b60, key=rodata+0x40, m=0x20)`.
Returns pointer to `.bss[0x2b60:0x2b80]` = 32 bytes → Dart reads via `asTypedList(32)` as `getAESKey()`.

### partthree_2 (0x8a4) :  returns AES IV material
Calls `randFunc2(src=rodata+0x20, dst=.bss@0x2b80, key=rodata+0x30, m=0x10)`.
Returns pointer to `.bss[0x2b80:0x2b90]` = 16 bytes → `getAESIV()`.

Both functions write into writable `.bss`, so the results are real (not the dummy `adr` addresses seen in a naive disassembly read). Confirmed by re-deriving: `partthree_1[0] = rotR8(rodata[0]^rodata[0x40],3) = rotR8(0x02^0x5a,3) = 0x0b`.

## 3. Kotlin layer :  `classes3.dex` (decompiled with jadx)

### `piecesOf` (object, `INSTANCE`)
Fields: `oB1`, `oB2`, `xP1`, `xP2`, `parttwo_1`, `parttwo_2`.
- `rR(byte v, int c)` = `(byte)((v >> c) | (v << (8 - c)))`. **IMPORTANT:** Kotlin `byte` is signed and `>>` is arithmetic. A high-bit byte shifted right sign-extends, so this is **not** a plain unsigned rotate. This single detail caused early decryption failures.
- `tB(byte[] i, byte[] p)` = `bArr[i2] = rR((byte)(i[i2] ^ p[i2 % p.length]), 3)`.
- Static init:
  - `xP1 = {90,107,124,-115,-98,-81,-80,-63,-46,-29,-12,5,22,39,56,73}`
  - `xP2 = {26,43,60,77,94,111,112,-127,-110,-93,-76,-59,-42,-25,-8,9}`
  - `oB1 = {96, Base64.padSymbol(=61), -21, 16, 21, -54, 113, -66, 43, 115, -82, -16, -123, 125, 119, -127, 31, 53, 44, 7, 59, 97, 8, -41, 45, -104, 16, -93, 9, 20, -33, -12}`
  - `oB2 = {-96, 1, 2, ..., 15}`
  - `parttwo_1 = tB(oB1, xP1)` (32 B); `parttwo_2 = tB(oB2, xP2)` (16 B)

### `AESService`
`static const platform = MethodChannel('parttwo')`; `getparttwo()` invokes `'parttwo'` and returns `{"key": parttwo_1[:18], "iv": parttwo_2[:7]}`.

### `AESNativeLib`
Singleton over `DynamicLibrary.open('libmenascyber.so')`.
- `getAESKey()` = `lookupFunction('partthree_1')` → 32 B.
- `getAESIV()` = `lookupFunction('partthree_2')` → 16 B.

### `AESCombinedService.getflag()` (the assembly)
```
partoneData   = await partone()                                  // {key, iv}
parttwoData   = await _aesService.getparttwo()                   // {key:18B, iv:7B}
partthreeKey  = _nativeLib.getAESKey()                           // 32 B (native)
partthreeIV   = _nativeLib.getAESIV()                            // 16 B (native)
combinedKey   = partone.key[:8] + parttwo.key[:8] + partthreeKey[:16]   // 32 B
combinedIV    = partone.iv[:4]  + parttwo.iv[:4]  + partthreeIV[:8]      // 16 B
return {"key": combinedKey, "iv": combinedIV}
```

### `partone()` (hardcoded + deterministic shuffle)
```
_hardcodedKey = [(i+1)%256 for i in 0..31]   -> [1,2,...,32]
_hardcodedIV  = [(i+10)%256 for i in 0..15]  -> [10..25]
_deterministicShuffle(list, shift) = list[(i+shift)%len]
shuffledKey = _deterministicShuffle(_hardcodedKey, 5)
shuffledIV  = _deterministicShuffle(_hardcodedIV,  3)
return {key: shuffledKey, iv: shuffledIV}
```

## 4. Dart layer :  `flag.dart` (readable text inside `kernel_blob.bin`)
Path: `file:///C:/Users/biruk/dev/menascyber/menascyber/lib/flag.dart`.

```
class Finally {
  _encryptedFlagBase64 = 'aZ/KF0GsnN81j5XStQyKz3vXtktTVN5zFqy5lwTmub6fx5w70c+p08O0OWcn/9nh'
  decryptFlag():
    aesService = AESCombinedService()
    flagData   = await aesService.getflag()        // {key: combinedKey, iv: combinedIV}
    encrypter  = Encrypter(AES(Key(flagData['key']), mode: AESMode.cbc))
    decrypted  = encrypter.decrypt(Encrypted.fromBase64(_encryptedFlagBase64), iv: IV(flagData['iv']))
    // NOTE: source has "Developer forgot to uncomment" and returns a placeholder,
    // but the decryption call itself is the real path :  we replicate it directly.
}
```
Uses the `encrypt` package (encrypt-5.0.3), AES-256-CBC, PKCS7 padding. Ciphertext = 48 bytes (base64-decoded).

## 5. Assembly and decryption

Fragment values (computed, see `solve.py`):
- `partone.key[:8]`   = `060708090a0b0c0d`   (shuffled `[1..32]` by 5)
- `partone.iv[:4]`    = `0d0e0f10`             (shuffled `[10..25]` by 3)
- `parttwo.key[:8]`   = `47caf2f3f1acf8ef`     (signed `tB(oB1,xP1)`)
- `parttwo.iv[:4]`    = `f745c7c9`             (signed `tB(oB2,xP2)`)
- `partthreeKey[:16]` = `0b4dcfd15355d6d85b5ddfc14345c6c8`  (native `partthree_1`)
- `partthreeIV[:8]`   = `5751d3dd5f59dac4`   (native `partthree_2`)

```
combinedKey (32 B) = 060708090a0b0c0d47caf2f3f1acf8ef0b4dcfd15355d6d85b5ddfc14345c6c8
combinedIV  (16 B) = 0d0e0f10f745c7c95751d3dd5f59dac4
```

Decrypt:
```
AES-256-CBC(key=combinedKey, iv=combinedIV)(
    base64decode('aZ/KF0GsnN81j5XStQyKz3vXtktTVN5zFqy5lwTmub6fx5w70c+p08O0OWcn/9nh')
)
= HTB{It's_great_to_puzzle_the_pieces}
```

## Verification
The reference solver `solve.py` prints exactly `b"HTB{It's_great_to_puzzle_the_pieces}"`. Plaintext is well-formed English inside the `HTB{...}` format, confirming correct key/IV assembly and ciphertext.

## Submission
Submit `HTB{It's_great_to_puzzle_the_pieces}` as the Jigsaw challenge flag on Hack The Box.

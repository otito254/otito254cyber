# HTB Jigsaw :  POC (Working Solver)

## Result
**Flag:** `HTB{It's_great_to_puzzle_the_pieces}` :  verified by direct decryption.

## Solver
`/home/scop/Documents/htb-portfolio/challenges/htb-jigsaw/solve.py` (copy of `solve2.py` from the scratch workspace).

## How the solver works
The flag is encrypted with AES-256-CBC using a key and IV assembled from three fragments:

1. **partone** (Dart, hardcoded + deterministic shuffle)
2. **parttwo** (Kotlin, `piecesOf.tB` :  signed-byte rotation)
3. **partthree** (native `libmenascyber.so`, `randFunc2` into `.bss`)

`combinedKey = partone.key[:8] + parttwo.key[:8] + partthreeKey[:16]` (32 B)
`combinedIV  = partone.iv[:4]  + parttwo.iv[:4]  + partthreeIV[:8]`      (16 B)

Then `AES-256-CBC.decrypt(combinedKey, combinedIV, base64-encoded flag)`.

## Critical detail
Kotlin's `rR(byte v, int c)` = `(byte)((v >> c) | (v << (8 - c)))` uses **signed** `byte` with arithmetic right shift. Reproducing `parttwo` requires this signed semantics; an unsigned rotate produces the wrong key and decryption fails.

## Prerequisites
- Python 3
- `pycryptodome` (`pip install pycryptodome`)

## Usage
```
python3 solve.py
```
Expected output:
```
combinedKey : 060708090a0b0c0d47caf2f3f1acf8ef0b4dcfd15355d6d85b5ddfc14345c6c8 len 32
combinedIV  : 0d0e0f10f745c7c95751d3dd5f59dac4 len 16
DECRYPTED: b"HTB{It's_great_to_puzzle_the_pieces}"
```

## Source data embedded in solver
The solver hardcodes the recovered byte arrays (`oB1`, `oB2`, `xP1`, `xP2`, rodata slices) and the base64 ciphertext, so it runs standalone against the extracted `libmenascyber.so`. It reads `rodata` directly from `mobile_jigsaw/apk_extract/lib/arm64-v8a/libmenascyber.so` at file offset `0x588` (size `0x60`).

## Submission
Submit `HTB{It's_great_to_puzzle_the_pieces}` on the Hack The Box Jigsaw challenge page.

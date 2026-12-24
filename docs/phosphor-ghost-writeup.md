# Phosphor Ghost :  Technical Writeup (Public Copy)

**Platform:** Hack The Box · **Category:** Misc · **Difficulty:** Medium ·
**Reward:** 390 XP · **Released:** 18 September 2026
**Target:** HTB challenge files (address withheld in this public copy)
**Captured:** 2026-12-10 · **Flag:** withheld in this public copy

> Authorized lab work. This documents a Hack The Box challenge used for practice;
> the techniques are for authorized testing only.

> This is a sanitized public copy. The flag value is intentionally omitted. The
> full chain was verified against the challenge archive; the local working record
> retains the captured value.

## 1. Summary

The challenge provides a 683-byte `wraith_runner.vram` snapshot from a fictional
Halcyon console. The file is a custom `PHOS` image: a 64-entry 8×8 monochrome
glyph table followed by two null-terminated glyph-index strings. The first string
decodes to a status line; the second is not plaintext and must be deobfuscated.

The first index string decodes to `SIGNAL LOST`. The second index string is
XORed with `0x10`; after deobfuscation it decodes to a flag. The flag was
recovered and is withheld from this public copy.

## 2. Provided artifact

The archive is 412 bytes and contains one file, `wraith_runner.vram` (683 bytes).
The archive is password-protected; the password is not reproduced here. The file
begins with the ASCII magic `PHOS`.

## 3. File format

The layout is:

- `0x00`–`0x1f`: 32-byte header
- `0x20`–`0x21f`: 64 glyphs × 8 bytes, each an 8×8 monochrome bitmap
- `0x220`–`0x226`: 7 bytes of padding/metadata
- `0x227`–`0x29e`: first index string (12 bytes including its NUL)
- `0x29f`–`0x2aa`: second index string (24 bytes including its NUL)

The glyph table uses even indices; the odd slots are unused. The index strings
use 16-byte glyph numbers, so index `i` maps to the 8-byte glyph at `2*i`.

## 4. First string

The first index string is:

`00 07 03 02 05 01 04 00 04 06 07 08 00`

Mapping those indices through the glyph table yields:

`SIGNAL LOST`

This is the on-screen status line.

## 5. Second string and deobfuscation

The second index string begins:

`07 0b 05 0e 05 0c 0a 08 03 06 0d 02 08 0d 09 07 01 04 09 07 01 0a 0f 00`

Read directly, several indices point at zero glyphs, so the string is not plain
glyph indices. XORing every byte with `0x10` produces valid glyph indices:

`17 1b 15 1e 15 1c 1a 18 13 16 1d 12 18 1d 19 17 11 14 19 17 11 1a 1f 10`

Mapping those through the font yields the flag. The final byte is the NUL
terminator and is not part of the flag. The glyphs used for `{` and `}` are
indices 30 and 31 in the 16-byte index space.

The deobfuscation is a single-byte XOR; the key is not present in the file
metadata and was recovered by matching the known `HTB{` prefix.

## 6. Public PoC

The public PoC reads `wraith_runner.vram`, extracts the second index string,
applies the `0x10` XOR, and maps the result through the font. It prints the flag
when run; the flag value is not hardcoded in the public source.

## 7. Tools

- `unzip` :  recover the artifact
- Python 3 :  parse the `PHOS` header, glyph table, and index strings
- `xxd`/`file` :  sanity checks

## 8. Key learning

A small custom container can hide a two-layer puzzle: a readable status string
and an obfuscated second string. Checking whether an index string is directly
decodable, and trying a single-byte XOR when the prefix is known, recovers the
second line without needing a full disassembly.
# CubeMadness2 :  EXECUTIVE_REPORT.md

## Management Summary

### Challenge: CubeMadness2
- **Difficulty:** Easy (4.6★, 63 votes, 260 XP)
- **Category:** Reversing / game client (Unity IL2CPP)
- **Status:** SOLVED (image recovered; O/0 mix ambiguous :  two candidates)
- **Flag (candidate A):** `HTB{O8FUSC473D_4ND_UNKN0WN}` :  most likely;
  all-`O` and all-`0` were rejected.
- **Alternative (candidate B):** `HTB{08FUSC473D_4ND_UNKNOWN}`.

### Executive Summary
CubeMadness2 is a Unity 2020.3.30f1 game shipped as a Windows IL2CPP build.
The flag is not stored in plain sight: the game's string table is hidden in an
obfuscated 19,992-byte static array inside `<PrivateImplementationDetails>`,
decoded at runtime with a simple position-dependent XOR. Decoded, the blob
contains a base64-encoded PNG. That PNG is a 1280×720 image with the flag
text printed on it. The font renders `O` and `0` identically, so the image
cannot distinguish the O/0 mix; all-`O` and all-`0` readings were rejected by
HTB, leaving candidates A and B.

### What Happened
1. Extracted the challenge zip and identified a Unity IL2CPP client
   (`GameAssembly.dll` + `global-metadata.dat`).
2. Dumped the IL2CPP metadata and decompiled the game assembly with Cpp2IL.
   The relevant classes are:
   - `m` :  holds a `SpriteRenderer` and a base64 string (`rmy`); `Start()`
     base64-decodes `rmy` into a `Texture2D` and assigns it to the renderer.
   - `FlagCheck : m` :  the victory/display component.
   - `CubeCounter : j` :  renders `Cubes: <n> / 20`.
3. Found the obfuscated string blob in the `<PrivateImplementationDetails>`
   static constructor and reversed its decode: `out[i] = in[i] ^ (i & 0xff) ^ 0xAA`.
4. Applied the XOR, carved the base64 PNG, decoded it, and OCR'd the result.

### Impact
- Full recovery of the image text and all four O/0 candidates without playing
  the game; the exact mix is ambiguous from the image alone.
- The obfuscation is a static position-dependent XOR, not real protection:
  the key is derivable from the index alone and the blob is recoverable from
  the constructor's initialization data.
- Any client-side flag/asset hidden the same way should be treated as public.

### Remediation / Hardening Takeaway
- Do not rely on obfuscation for secrecy. If a flag or asset must be protected,
  keep it server-side and validate authorization server-side.
- If client-side assets must be concealed, use proper encryption with a
  key not derivable from the client, and accept that a determined reverse
  engineer will ultimately recover them.

### Evidence
- `WRITEUP.md` :  technical analysis and disassembly excerpts
- `POC.md` :  working solver and actual execution output
- `solve.py` :  reproducible solver
- `flag.png` :  extracted flag image (1280×720)
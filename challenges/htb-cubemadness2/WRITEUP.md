# CubeMadness2 :  WRITEUP.md

## Technical Deep-Dive

### 1. Recon
The challenge ships a 19 MB zip containing a Unity game. After extracting with
the password `hackthebox`:

```
CubeMadness2/
  CubeMadness2.exe
  GameAssembly.dll
  HackTheBox CubeMadness2_Data/
    il2cpp_data/Metadata/global-metadata.dat   (2,372,880 bytes)
    level0                                     (81,492 bytes, main scene)
    sharedassets0.assets                       (1,243,996 bytes)
    globalgamemanagers.assets
```

`global-metadata.dat` reports metadata version 27 / Il2Cpp 27.1 and the game
reports Unity `2020.3.30f1`. This is an IL2CPP build: managed C# is compiled to
native code in `GameAssembly.dll`, with the type/method metadata in
`global-metadata.dat`.

The scene (`level0`) contains 157 objects: 41 GameObjects, 27 MonoBehaviours,
20 SpriteRenderers, 14 PolygonCollider2Ds, a Player, a Main Camera, UI frames,
and a `cubeCounter` object. The relevant MonoBehaviours are:

| Script path | Class | Role |
|---|---|---|
| 247 | `Cube : g` | cube player trigger logic |
| 541 | `FlagCheck : m` | victory/image display |
| 751 | `CubeCounter : j` | score UI (`Cubes: <n> / 20`) |

`Cube`, `CubeCounter`, and `FlagCheck` are empty subclasses; the logic lives in
their base classes `g`, `j`, and `m`.

### 2. IL2CPP Dump and Game Logic
Il2CppDumper 6.7.46 (with `GameAssembly.dll`, not the `.exe`) produced
`dump.cs` / `script.json`. Cpp2IL 2022.0.7 then produced per-class IL/ASM dumps.

The `m` class is the image-display component:

```csharp
public class m : MonoBehaviour {
    private SpriteRenderer rmx;   // 0x18
    private string rmy;           // 0x20

    private void Start() {
        rmx = GetComponent<SpriteRenderer>();
        byte[] bytes = Convert.FromBase64String(rmy);
        var tex = new Texture2D(0x500, 0x2D0);      // 1280 x 720
        ImageConversion.LoadImage(tex, bytes);
        tex.sprite = Sprite.Create(tex, new Rect(0,0,tex.width,tex.height),
                                  new Vector2(0.5f,0.5f), 100f);
        rmx.sprite = tex;
        rmx.enabled = false;
    }
}
```

So the game embeds images as base64 strings. `FlagCheck : m` only has a
constructor that calls `base..ctor()`; the actual image data is not serialized
on the scene object (its `level0` blob is 32 bytes :  just script + GameObject
pointers). The string must come from the game's obfuscated static string table.

The `j` (`CubeCounter`) class builds its text from a string cache. For example,
its `Update` does:

```
text = a_(7, 270, 7) + count.ToString() + a_(8, 277, 5)
```

which resolves to `"Cubes: " + n + " / 20"`. The `a_` helper reads from the
same obfuscated blob.

### 3. The Obfuscated String Blob
The class `<PrivateImplementationDetails>{9BE6900D-7F10-415B-A050-2A610C27C39D}.a`
contains:

- `static a_ a_` :  a 19,992-byte static blob
- `static byte[] a__` :  the decoded byte array (19,992 bytes)
- `static string[] a___` :  a 16-entry cache of decoded strings
- `static string a_(int cacheIndex, int offset, int length)` :  returns
  `Encoding.UTF8.GetString(a__, offset, length)` and caches it in `a___[cacheIndex]`

The `.cctor` (RVA `0x18073E6E0`) does:

1. Allocate `byte[19992]` and a `string[16]`.
2. `RuntimeHelpers.InitializeArray(a__, <static blob>)` :  the static blob is
   the 19,992-byte initializer.
3. Loop over every byte:

```asm
; for (int i = 0; i < a__.Length; i++)
movzx ecx, al          ; cl = i & 0xff
inc eax
xor cl, [r8+rdx+0x20]  ; cl ^= a__[i]
xor cl, 0xAA           ; cl ^= 0xAA
mov  [r8+rdx+0x20], cl ; a__[i] = cl
```

i.e. at runtime:

```python
decoded[i] = blob[i] ^ (i & 0xFF) ^ 0xAA
```

The 19,992-byte initializer is recoverable from the cctor disassembly
(Cpp2IL prints the full `InitializeArray` value list). Applying the XOR yields
a printable buffer containing a run of base64 strings separated by `=`:

```
PlayertWgxJ0rHAFbzll7gkLHZ56Nw8acV92w7lsVjwFf5Qko=...
Cubes:  / 20Vi6LT5D63iyVTrAwpgRpUWPSRdBPdiIuI60LuqmdhS4=...
...
iVBORw0KGgoAAAANSUhEUgAABQAAAALQCAIAAABAH0oBAAAFXglUWHRYTWluZWFz...
...
HorizontalJump
```

The PNG starts at offset 458 (`iVBORw0KGgo`). Taking the base64 segment up to
the next `=` separator and decoding it produces a valid 1280×720 PNG
(14,639 bytes).

### 4. Extracting and Reading the Flag
The decoded PNG was saved as `flag.png`. Tesseract with
`tesseract flag.png stdout --psm 7` reads:

```
HTB{O8FUSC473D_4ND_UNKNOWN}
```

That all-`O` reading is not necessarily the flag. The font renders `O` and `0`
with the same oval plus a 4x4 centre dot (separate connected components at
x≈412 and x≈891), so the image cannot distinguish the two characters. The
all-`O` reading and the dot-based all-zero reading
(`HTB{08FUSC473D_4ND_UNKN0WN}`) were both rejected by HTB. The image is
therefore ambiguous between the four O/0 combinations; the two remaining
candidates are:

```
HTB{O8FUSC473D_4ND_UNKN0WN}     (A: first O, second 0)
HTB{08FUSC473D_4ND_UNKNOWN}     (B: first 0, second O)
```

Verification details:
- Tesseract with `--psm 6`, `--psm 7`, and `--psm 11` all read the two glyphs as
  `O`; that is an OCR limitation, not the flag text.
- The two centre dots are 4x4 components (area 16) at the exact centre of the
  first and last-but-one glyphs; they are the font's zero/O marker, but the
  font does not distinguish O from 0.
- A pixel-gap analysis shows no space-sized gap before the closing brace; the
  space some OCR passes insert before `}` is an artifact.
- The leet reading is consistent for either mix: `O8FUSC473D`/`08FUSC473D` =
  "Obfuscated" (`8`=b, `4`=a, `7`=t, `3`=e), `4ND` = "And", and
  `UNKNOWN`/`UNKN0WN` = "Unknown".
- Both all-`O` and all-`0` were rejected; the two mixes remain.

### 5. Why This Works
The obfuscation is a static, position-dependent XOR with an index-derived key.
The initializer blob is present in the constructor's static data, and the decode
routine is trivial. The base64 PNG is then a standard encoded image, so the
flag is recoverable purely statically :  no game execution or memory access is
needed.

### 6. Reproducibility
`solve.py` performs the full chain: Cpp2IL analysis → cctor blob extraction →
XOR decode → PNG carve → OCR → candidate generation. Running it against the
extracted game prints:

```
[+] blob 19992 bytes, decoded 19992, PNG 14639 bytes
[+] OCR: HTB{O8FUSC473D_4ND_UNKNOWN}
[+] all-zero candidate: HTB{08FUSC473D_4ND_UNKN0WN}
[+] candidates (font renders O/0 identically):
  HTB{O8FUSC473D_4ND_UNKNOWN}
  HTB{O8FUSC473D_4ND_UNKN0WN}
  HTB{08FUSC473D_4ND_UNKNOWN}
  HTB{08FUSC473D_4ND_UNKN0WN}
```
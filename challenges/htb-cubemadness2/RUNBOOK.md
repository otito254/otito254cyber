# CubeMadness2 :  RUNBOOK.md

## Operational Guide

### Challenge Overview
- **Challenge:** CubeMadness2 (Easy, 4.6★, 63 votes, 260 XP)
- **Category:** Reversing :  Unity/IL2CPP game client
- **Flag (candidate A):** `HTB{O8FUSC473D_4ND_UNKN0WN}` :  most likely;
  the all-`O` and all-`0` readings were both rejected by HTB.
- **Alternative (candidate B):** `HTB{08FUSC473D_4ND_UNKNOWN}`.
- **Zip:** `a12c7365-32e0-425e-8586-41d85153daa6.zip` (password `hackthebox`)
- **Note on the zip name:** the UUID in the challenge prompt (`…360e-437d-84c9-c740f72d8df4`) is not present in `~/Downloads/`; the CubeMadness2 build that is present is `a12c7365-32e0-425e-8586-41d85153daa6.zip` (20 MB, contains `CubeMadness2/`).

### Artifacts
```
CubeMadness2/
  CubeMadness2.exe            (Windows host, Unity 2020.3.30f1)
  GameAssembly.dll            (IL2CPP managed code, x64)
  HackTheBox CubeMadness2_Data/
    il2cpp_data/Metadata/global-metadata.dat
    level0                    (main scene, 157 objects)
    sharedassets0.assets      (textures/sprites)
    globalgamemanagers.assets (MonoScript/type registry)
```
The game is a 2D cube-collector: the `CubeCounter` UI reads `Cubes: <n> / 20`, and
`FlagCheck : m` is the victory/display component. `m` stores a base64 image in
`rmy` and decodes it with `Convert.FromBase64String` in `Start()`.

### Toolchain Used
- Il2CppDumper 6.7.46 (net6 build) + .NET 8 runtime (`DOTNET_ROLL_FORWARD=Major`)
- Cpp2IL 2022.0.7 Linux build
- Python 3.13, UnityPy (inspection only), tesseract-ocr

### Pipeline
1. **Unpack** the zip with the challenge password.
2. **Confirm the IL2CPP images** :  `GameAssembly.dll` + `global-metadata.dat`.
3. **Dump metadata/methods** with Il2CppDumper (signatures and RVAs). Note: the
   dumper must be given `GameAssembly.dll` as the il2cpp binary; auto mode with
   the `.exe` reports `CodeRegistration: 0` and fails.
4. **Decompile the game assembly** with Cpp2IL (`--run-analysis-for-assembly
   Assembly-CSharp`). This yields per-class method dumps, including the
   `<PrivateImplementationDetails>{...}.a` static constructor.
5. **Recover the obfuscated string blob** from the `.cctor` disassembly: the
   cctor allocates `byte[19992]`, fills it with `RuntimeHelpers.InitializeArray`
   from the `a_` static blob, then XORs every byte with `(i & 0xff) ^ 0xAA`.
6. **Decode and carve** the base64 PNG out of the decoded blob.
7. **OCR** the PNG with `tesseract --psm 7` and normalise the brace spacing.

### Exact Commands
```bash
# 1. Extract
mkdir -p ~/tmp/cubemadness2 && cd ~/tmp/cubemadness2
unzip -P hackthebox \
  /home/scop/Downloads/a12c7365-32e0-425e-8586-41d85153daa6.zip

# 2. Il2CppDumper (optional, for class/method signatures)
export PATH=$HOME/.dotnet:$PATH
DOTNET_ROLL_FORWARD=Major dotnet Il2CppDumper.dll \
  "CubeMadness2/GameAssembly.dll" \
  "CubeMadness2/HackTheBox CubeMadness2_Data/il2cpp_data/Metadata/global-metadata.dat" \
  dump2 < /dev/null

# 3. Cpp2IL analysis of the game assembly
/tmp/cpp2il --game-path "CubeMadness2" \
  --run-analysis-for-assembly Assembly-CSharp \
  --output-root /tmp/cpp2il_out \
  --disable-registration-prompts --parallel

# 4. Solve (recovers blob, decodes, extracts PNG, OCRs)
python3 /home/scop/Documents/htb-cubemadness2/solve.py \
  "/home/scop/.hermes/cache/scratch/cubemadness2/CubeMadness2"
```

### Result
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

### Troubleshooting / Pitfalls
- `Il2CppDumper` with the `.exe` as the il2cpp input fails (`CodeRegistration:
  0`, `MetadataRegistration: 0`). Use `GameAssembly.dll`.
- Il2CppDumper waits for a keypress after dumping; redirect stdin
  (`< /dev/null`) when running non-interactively.
- Cpp2IL defaults to `./cpp2il_out`; pass `--output-root` to keep things tidy.
- The `FlagCheck` MonoBehaviour in `level0` is only **32 bytes** :  its base
  class fields are not serialized, so the flag image is **not** in the scene.
  It lives in the obfuscated static blob that the game reads at runtime.
- Tesseract can emit a space before the closing `}`; the flag itself has no
  spaces. `solve.py` normalises whitespace around braces.
- The flag font renders `O` and `0` with the same oval plus a 4x4 centre dot,
  so the image cannot distinguish them. Tesseract reads the glyphs as `O`,
  producing `HTB{O8FUSC473D_4ND_UNKNOWN}`; the dot-based correction produces
  the all-zero `HTB{08FUSC473D_4ND_UNKN0WN}`. Both were rejected by HTB. The
  image is therefore ambiguous between the four O/0 combinations; the two
  remaining candidates are `HTB{O8FUSC473D_4ND_UNKN0WN}` (A) and
  `HTB{08FUSC473D_4ND_UNKNOWN}` (B). `solve.py` prints all four so the correct
  mix can be submitted.

### Evidence
- `solve.py` :  reproducible end-to-end solver
- `flag.png` :  extracted 1280×720 flag image (14639 bytes)
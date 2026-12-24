# ARMs Race :  Writeup (Technical Deep-Dive)

**Challenge:** ARMs Race  
**Platform:** Hack The Box (ktito254)  
**Difficulty:** Easy (4.7 / 260 XP)  
**Target:** `154.57.164.74:35321`  
**Flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`  

---

## 1. Recon

Initial contact with the service:

```bash
nc -vn 154.57.164.74 35321 </dev/null
```

The banner immediately begins a level:

```
Level 1/50: 370301e3ea120ce3721e4de39b2808e39f2f49e3900100e0900200e0f71300e3...
Register r0: 
Timeout! You took too long to provide input.
```

Key observations:
- 50 sequential levels (`Level 1/50` … `Level 50/50`)
- Each level is hex-encoded machine code
- The service expects a value for `Register r0`
- No input → timeout

The hex decodes to 32-bit ARM instructions. A probe capture (`probe.py`) saved the full level-1 buffer for offline analysis.

---

## 2. Protocol Format

Per level, the stream is:

```
Level <N>/50: <hex ARM code>\s*Register r0:
```

The solver must:
1. Read until `Register r0:` appears
2. Extract the hex string between the level header and the prompt
3. Convert hex → raw bytes
4. Emulate → get `r0`
5. Send `str(r0) + "\n"`
6. Trim the receive buffer through the prompt so the next level's header isn't confused with leftover text

The hex length grows per level (~468 bytes at level 1 → ~2344 bytes at level 50), i.e. ~119–586 instructions.

---

## 3. Level 1 Disassembly (Capstone)

The first level is straight-line ARM-32, little-endian. Capstone output (excerpt):

```
00010000: movw r0, #0x1337
00010004: movw r1, #0xc2ea
00010008: movt r1, #0xde72
0001000c: movw r2, #0x889b
00010010: movt r2, #0x9f9f
00010014: mul r0, r0, r1
00010018: mul r0, r0, r2
...
0001002c: orr r0, r0, r1
00010030: orr r0, r0, r2
...
0001005c: rsb r0, r0, #0
...
000100cc: eor r0, r0, r1
000100d0: eor r0, r0, r2
...
```

The code builds a 64-bit constant in `r1`/`r2` via `movw` (low 16 bits) + `movt` (high 16 bits), then mixes it into `r0` with `mul`, `orr`, `eor`, `add`, `sub`, `sbc`, `rsb`. No branches, no memory ops, no syscalls :  pure register computation ending with `r0` holding the answer.

Unicorn emulation of level 1 (verified offline):

```
code bytes: 468  instructions: 117
PC final: 0x101d4
r0 = 3636055929 0xd8b9cf79
```

---

## 4. Solver Design (solve.py)

### Emulation (Unicorn)

```python
mu = Uc(UC_ARCH_ARM, UC_MODE_ARM | UC_MODE_LITTLE_ENDIAN)
mu.mem_map(BASE, 0x20000)          # BASE = 0x10000
mu.mem_write(BASE, code)
mu.reg_write(UC_ARM_REG_R0, 0)
mu.reg_write(UC_ARM_REG_PC, BASE)

def hook(uc, address, size, user_data):
    if steps > 500000: raise Exception("too many steps")
    if address < BASE or address >= BASE + 0x20000:
        raise Exception("PC out of mapped range")

mu.hook_add(UC_HOOK_CODE, hook)
mu.emu_start(BASE, BASE + len(code) + 4)
r0 = mu.reg_read(UC_ARM_REG_R0)
```

- ARM mode (not Thumb), little-endian
- `R0` starts at 0; `PC` at code base
- Code hook halts when PC leaves the mapped region (end of straight-line code)
- Step cap prevents runaway emulation

### Socket client

- Persistent TCP connection across all 50 levels
- Regex `Level (\d+)/50:\s*([0-9a-fA-F]+)\s*Register r0:` to find the last complete block in the buffer
- Buffer trimmed through `Register r0:` after each answer to avoid stale-header parsing bugs
- Decimal answer sent as `str(r0) + "\n"`

### Parsing pitfall fixed

An early version kept stale `Level N` matches in the buffer and captured non-hex text, crashing on `fromhex`. Fixed by always trimming through the `Register r0:` prompt and using the last regex match before it.

---

## 5. Full Solve

The solver ran levels 1–50 unattended. Every level returned an `r0` and the server advanced. Representative output:

```
Level  1: r0 = 3362834979 (0xc870ca23)  [119 insns]
Level 11: r0 = 1464377320 (0x57489fe8)  [237 insns]
Level 22: r0 = 2965127956 (0xb0bc4314)  [354 insns]
Level 32: r0 = 8192 (0x2000)            [474 insns]
Level 46: r0 = 0 (0x0)                  [583 insns]
Level 50: r0 = 376971386 (0x1678207a)   [586 insns]
```

After level 50 the server emitted the flag and closed:

```
HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}
```

---

## 6. Flag

`HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`

The flag text itself hints at the intended solution path: **Unicorn / Capstone / QEMU-style emulation** rather than manually computing each `r0` by hand ("…_4NyTH1N9_BUt_n0_M4nu4LLY" = "anything but manually").

---

## 7. Lessons Learned

- Always capture raw bytes from the socket rather than transcribing hex by hand (avoids off-by-one / typo errors).
- Trim network buffers through protocol delimiters between stages; stale text breaks regex parsing.
- Unicorn's code hook is a clean way to stop straight-line shellcode at its natural end without knowing the exact length.
- ARM-32 `movw`/`movt` pairs construct 32-bit immediates; disassembly with Capstone confirms the instruction set before emulating.

---

## 8. Artifacts

| File | Purpose |
|------|---------|
| `solve.py` | Live ARM emulator client (POC) |
| `RUNBOOK.md` | Operational procedure |
| `EXECUTIVE_REPORT.md` | Management summary |
| `test_level1.py` | Offline disassembly + emulation smoke test |
| `probe.py` | Raw socket capture helper |
| `level1_raw.bin` | Saved capture of level 1 |
| `solve_out.txt` | Full solver run log |

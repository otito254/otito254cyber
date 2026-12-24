# ARMs Race :  Runbook (Operational Guide)

**Challenge:** ARMs Race  
**Platform:** Hack The Box (ktito254)  
**Difficulty:** Easy (4.7 / 260 XP)  
**Target:** `154.57.164.74:35321`  
**Flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`  
**Artifacts:** `solve.py` (Unicorn/CAPstone ARM emulator client)  
**Directory:** `/home/scop/.hermes/cache/scratch/htb-armrace/`

---

## 1. Challenge Overview

The service sends 50 sequential levels. Each level is a blob of raw **32-bit ARM (little-endian, ARM mode :  not Thumb)** machine code sent as hex, followed by a `Register r0:` prompt. The player must execute the code and return the final value of register `r0` (decimal accepted) to advance. Level 50 returns the flag.

Protocol per level:
```
Level N/50: <hex ARM machine code>
Register r0: <player answers with decimal r0 value>
```

---

## 2. Prerequisites

| Tool | Purpose |
|------|---------|
| `python3` | Solver runtime |
| `unicorn` | CPU emulation (ARM) |
| `capstone` | Disassembly / sanity check |
| `pwntools` | Optional, available on host |
| `nc` | Manual recon |

Host: Parrot OS 7.4. All tools already on PATH / pip-installable.

Verify Python deps:
```bash
python3 -c "import unicorn, capstone; print('deps ok')"
```

---

## 3. Solve Procedure (Step-by-Step)

### Step 1 :  Recon
Connect once to learn the banner/format:
```bash
nc -vn 154.57.164.74 35321 </dev/null
```
Expected: `Level 1/50: <hex> ... Register r0: ` then a timeout if no input.

### Step 2 :  Capture a level
Save raw bytes to a file (the solver does this live; manual capture for inspection):
```bash
python3 probe.py > level1_raw.bin
```
`probe.py` connects, reads until `Register r0:`, and dumps the buffer.

### Step 3 :  Parse the level
Extract `Level N/50:` and the following hex string up to the `Register r0:` prompt. Convert hex → bytes.

### Step 4 :  Emulate with Unicorn
- Arch: `UC_ARCH_ARM`, mode `UC_MODE_ARM | UC_MODE_LITTLE_ENDIAN`
- Map memory at `0x10000`, write the code there
- Set `PC = 0x10000`, `R0 = 0`
- Add a code hook that raises when PC leaves the mapped region (stops execution at end of code)
- Run `emu_start(BASE, BASE + len(code) + 4)`
- Read `R0` → that's the answer

### Step 5 :  Submit the answer
Send `str(r0) + "\n"` over the same socket. Trim the receive buffer through the `Register r0:` prompt before the next level so stale "Level N" matches don't corrupt parsing.

### Step 6 :  Repeat
Loop for levels 1–50. After level 50 the server prints the flag and closes.

---

## 4. Running the Solver

```bash
cd /home/scop/.hermes/cache/scratch/htb-armrace
python3 solve.py
```

`solve.py` handles connection, parsing, emulation, answer submission, and buffer trimming across all 50 levels. It prints each level's `r0` and the final flag at the end.

Example output tail:
```
Level 49: r0 = 996956217 (0x3b6c5839)  [584 insns]
Level 50: r0 = 376971386 (0x1678207a)  [586 insns]
Reached level 50. Final buffer:
  HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}
```

---

## 5. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `non-hexadecimal number` in `fromhex` | Buffer not trimmed; stale hex text captured | Trim buffer through `Register r0:` before parsing; use last regex match |
| Wrong answer / level repeats | Answer sent in wrong format | Send decimal string + `\n` (verified working) |
| PC out of mapped range | Code jumps outside mapped memory | Increase map size (`0x20000`) and hook bounds check |
| Timeout on a level | Emulation infinite loop | Add step cap (e.g. 500,000 instructions) in the code hook |

---

## 6. Files

- `solve.py` :  live ARM emulator client (the POC)
- `test_level1.py` :  offline disassembly + emulation smoke test
- `probe.py` :  raw socket capture helper
- `level1_raw.bin` :  saved capture of level 1
- `solve_out.txt` :  full solver run log

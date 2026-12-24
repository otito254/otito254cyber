# ARMs Race :  Executive Report

**Challenge:** ARMs Race  
**Platform:** Hack The Box (user: ktito254)  
**Difficulty / Rating:** Easy :  4.7 ★ (46 votes) / 260 XP  
**Target:** `154.57.164.74:35321`  
**Status:** SOLVED :  flag captured  
**Flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`  
**Assessment date:** 2026-12-23  
**Method:** Unicorn-based ARM emulation + Capstone disassembly  

---

## 1. Summary

ARMs Race is a 50-level binary-emulation challenge. The target service transmits raw 32-bit ARM machine code (hex-encoded) one level at a time and demands the final value of register `r0` after executing that code. Correct answers advance to the next level; level 50 yields the flag.

The challenge was solved by emulating each level's ARM blob with the Unicorn engine and submitting the resulting `r0` value. All 50 levels were completed in a single automated run.

---

## 2. Objective & Scope

| Item | Detail |
|------|--------|
| Goal | Execute 50 ARM code snippets, return final `r0` for each, capture flag |
| Target scope | Single TCP service, port 35321 |
| Allowed tooling | Local emulation (Unicorn/Capstone), socket client |
| Restrictions | No source code, no symbols :  black-box machine code only |

---

## 3. Technical Approach

1. **Recon:** Bare `nc` confirmed the `Level N/50: <hex>` / `Register r0:` protocol.
2. **Parsing:** Each level's hex string was extracted from the socket stream and converted to raw bytes.
3. **Disassembly (sanity check):** Capstone confirmed straight-line ARM-32 (little-endian) :  `movw`/`movt`/`mul`/`orr`/`eor`/`add`/`sub`/`rsb` constructing `r0`. No branches, syscalls, or memory accesses observed.
4. **Emulation:** Unicorn (`UC_ARCH_ARM`, ARM mode, little-endian) executed each blob from `PC = 0x10000` with `R0 = 0`; a code hook halted execution once PC left the code region.
5. **Submission:** The decimal `r0` value was sent back; the buffer was trimmed through the prompt to prevent cross-level parsing drift.
6. **Completion:** Level 50 returned the flag.

---

## 4. Results

| Metric | Value |
|--------|-------|
| Levels completed | 50 / 50 |
| Instructions emulated | ~119–586 per level |
| Format accepted | Decimal `r0` |
| Final output | Flag captured |

**Flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`

---

## 5. Business / Security Relevance

- **Emulation as analysis:** When source is unavailable, CPU emulation (Unicorn) safely executes unknown machine code to observe register/memory effects without host risk.
- **ARM familiarity:** Challenge code is raw ARM-32; understanding `movw`/`movt` immediate construction and data-processing ops is essential.
- **Automation:** A socket client + emulator loop removes manual effort across 50 levels; the same pattern applies to protocol-based reversing and automated solving.
- **Defensive angle:** Untrusted machine code should never be executed natively; sandboxed emulation is the correct analysis primitive.

---

## 6. Recommendations

- Use Unicorn/CAPstone for black-box binary analysis when static reversing is impractical.
- Isolate emulation of untrusted code (Unicorn provides process isolation by default).
- Document the solver as a reusable template for similar "execute-and-return-register" challenges.

---

## 7. Artifacts

- `solve.py` :  ARM emulator client (POC)
- `RUNBOOK.md` :  operational procedure
- `WRITEUP.md` :  technical deep-dive

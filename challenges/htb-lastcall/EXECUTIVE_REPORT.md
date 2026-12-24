# EXECUTIVE_REPORT.md :  HTB Last Call

**Challenge:** Last Call (Easy, 4.4, 260 XP)
**Target:** `154.57.164.70:42144`
**Flag:** `HTB{th3_l3ad3rb04rd_w4s_n3v3r_th3_p01nt}`
**Assessment date:** 2026-12-20

## Executive Summary

The HTB Last Call challenge is a PIE-enabled static ELF binary implementing a high-score cabinet for a fictional arcade ("Pixel Palace"). An off-by-one bounds check in `submit_score` allows writing 48 bytes to slot index 10, which lies beyond the 10-slot cabinet array initialized by `init_cabinet`. This out-of-bounds write overwrites a control structure containing a flag field and a function pointer. The `closing_time` menu option dereferences this function pointer when the flag is non-zero, enabling arbitrary function execution.

By combining a PIE base leak (via `view_slot` slot 0's function pointer at offset 0x28) with the out-of-bounds write, an attacker can redirect execution to `open_vault_for_real`, which reads and prints the flag file. The flag `HTB{th3_l3ad3rb04rd_w4s_n3v3r_th3_p01nt}` was successfully captured from the live service.

## Risk Rating

| Factor | Rating | Rationale |
|--------|--------|-----------|
| Exploitability | High | No authentication; single TCP connection; reliable primitives |
| Impact | Medium | Flag disclosure; arbitrary function call within process context |
| Access required | None | Network-accessible service; no credentials needed |
| Remediation effort | Low | Fix bounds check to reject slot ≥ 10; validate function pointers |

## Technical Findings

### F1: Off-by-one bounds check in `submit_score` (Critical)

`submit_score` at offset 0x8c21 validates the slot index with `cmpq $0xa, %rax; jle`, accepting values 0–10 inclusive (11 slots). However, `init_cabinet` only zeroes 10 slots (0–9), and the cabinet array has space for exactly 10 × 0x30 bytes. Slot 10 writes 48 bytes out-of-bounds past the array, corrupting adjacent memory containing slot 10's flag and function pointer.

**Impact:** Arbitrary 48-byte write to a controlled memory region adjacent to the cabinet.

### F2: Function pointer dereference without validation (High)

`closing_time` at offset 0x8de1 checks if cabinet+0x1e0 (slot 10 flag) is non-zero, then calls `*(cabinet+0x1e8)` (slot 10 function pointer) without validating the pointer value. Combined with F1, this allows arbitrary function execution within the binary's address space.

**Impact:** Redirect execution to any function in the binary, including `open_vault_for_real`.

### F3: PIE information leak via `view_slot` (Medium)

`view_slot` prints a raw 48-byte dump of any slot. Slot 0's offset 0x28 contains `default_jingle`, a code pointer. Reading this leaks a runtime address, defeating ASLR/PIE.

**Impact:** Defeats PIE randomization, enabling reliable address calculation for the exploit.

## Remediation Recommendations

1. **Fix the bounds check:** Change `jle` to `jl` in `submit_score` so only slots 0–9 are accepted.
2. **Initialize all slots:** `init_cabinet` should zero all allocated slots, including slot 10 if it exists.
3. **Validate function pointers:** Before calling via function pointer, verify the pointer points within expected code regions.
4. **Remove debug info:** The not-stripped binary with debug info aids reverse engineering; strip symbols in production builds.
5. **Enable stack canaries / fortify source:** Additional mitigations to complicate exploitation.

## Conclusion

The challenge demonstrates a classic off-by-one leading to out-of-bounds write, combined with an unvalidated indirect call and an information leak. The exploit chain :  leak PIE base → overwrite function pointer → trigger indirect call :  is reliable and requires no brute force. The flag was captured from the live service on the first successful attempt.

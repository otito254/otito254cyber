# RUNBOOK.md :  HTB Last Call

**Challenge:** Last Call (Easy, 4.4, 260 XP)
**Target:** `154.57.164.70:42144`
**Working directory:** `/home/scop/Documents/htb-lastcall`
**Status:** Flag captured :  `HTB{th3_l3ad3rb04rd_w4s_n3v3r_th3_p01nt}`

## Overview

Pixel Palace's high-score cabinet has an off-by-one vulnerability: `submit_score` accepts slot index 10 (passes `cmpq $0xa; jle` bounds check), but `init_cabinet` only zeroes 10 slots (0–9). Writing to slot 10 goes out-of-bounds past the cabinet array, letting us overwrite slot 10's flag and function pointer. `closing_time` checks slot 10's flag (non-zero → proceed) and calls its function pointer. We leak the PIE base via `view_slot` slot 0 (offset 0x28 holds `default_jingle` pointer), compute `open_vault_for_real`'s runtime address, write it to slot 10, and trigger `closing_time` to print the flag.

## Prerequisites

- Python 3 with `socket`, `struct`, `re` (stdlib only)
- Network access to `154.57.164.70:42144`
- The `last_call` binary (not-stripped PIE static ELF with debug info) for offset reference

## Binary Offsets (from `last_call`)

| Symbol | Offset | Notes |
|--------|--------|-------|
| `submit_score` | 0x8c21 | OOB write: slot 10 accepted, 48-byte fread |
| `view_slot` | 0x8cf6 | 48-byte raw dump; offset 0x28 = function pointer |
| `open_vault_for_real` | 0x89cd | Opens/reads/prints `flag.txt` |
| `closing_time` | 0x8de1 | Checks slot 10 flag, calls slot 10 fn ptr |
| `init_cabinet` | 0x8a93 | Zeroes slots 0–9 only |
| `cabinet` | 0xd31e0 | Leaderboard base, 10 × 0x30-byte slots |
| `default_jingle` | 0x8999 | Default fn ptr in slot 0; leak target |
| `read_long` | 0x8b7a | fgets-based integer reader |

## Slot Struct (48 bytes / 0x30)

| Offset | Field | Value in Exploit |
|--------|-------|------------------|
| 0x00 (0) | flag (4 bytes) | `0x00000001` (non-zero) |
| 0x04 (4) | padding (4 bytes) | `0x00000000` |
| 0x08 (8) | function pointer (8 bytes) | `open_vault_for_real` runtime addr |
| 0x10 (16) | padding (32 bytes) | `0x00...` |

## Step-by-Step Execution

### 1. Connect and leak PIE base

```
nc 154.57.164.70 42144
```

1. Send `2` (view_slot), then `0` (slot 0).
2. Parse the 48-byte hex dump. Bytes at offset 40–47 (last 8 bytes) = `default_jingle` runtime address (LE).
3. Compute PIE base: `leaked_addr - 0x8999`.
4. Compute `open_vault_for_real`: `pie_base + 0x89cd`.

### 2. Overwrite slot 10

1. Send `1` (submit_score), then `10` (slot 10 :  passes OOB bounds check).
2. Send exactly 48 bytes:
   - Bytes 0–3: `\x01\x00\x00\x00` (flag = 1)
   - Bytes 4–7: `\x00\x00\x00\x00` (padding)
   - Bytes 8–15: `open_vault_for_real` address (LE, 8 bytes)
   - Bytes 16–47: zeros

### 3. Trigger closing_time

1. Send `3` (closing_time).
2. `closing_time` sees slot 10 flag ≠ 0, calls slot 10's function pointer → `open_vault_for_real` → prints flag from `flag.txt`.

## Exploit Script

`/home/scop/Documents/htb-lastcall/exploit.py` :  single-shot Python script performing leak + write + trigger.

```bash
python3 exploit.py
```

Expected output: `HTB{th3_l3ad3rb04rd_w4s_n3v3r_th3_p01nt}`

## Cleanup

No persistent changes to the target. Each `nc` connection spawns a fresh process with a new PIE base; the leak and exploit must run on the same connection.

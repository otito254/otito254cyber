# True Length :  Technical Writeup (Public Copy)

**Platform:** Hack The Box · **Category:** Pwn · **Difficulty:** Medium · **Reward:** 390 XP
**Target:** HTB spawn (address withheld in this public copy)
**Captured:** 2026-12-10 · **Flag:** withheld in this public copy

> Authorized lab work. This documents a Hack The Box challenge used for practice; the techniques are for authorized testing only.

> This is a sanitized public copy. The flag value and the spawned target address are intentionally omitted. The full chain was verified against the live spawn; the local working record retains the captured values.

## 1. Summary

The challenge provides a small C program and a stripped ELF64 PIE executable plus the target libc. The relay stores the first 256 bytes of a packet in a 256-byte global buffer, but `recv()` is called with `MSG_TRUNC`, so its return value is the true datagram length (up to 512), not the number of bytes written. The preview uses that return value to write from the 256-byte buffer, leaking adjacent pointers, and the normalize path uses the same return value as a copy length into a 128-byte stack buffer.

The result is a 256-byte stack overflow with a leaked PIE/libc address pair. A ROP chain using `pop rdi; ret`, `/bin/sh`, an alignment `ret`, and `system` spawned a shell as the `ctf` user; `/flag` was readable by that account.

## 2. Provided files and deployment

```
true-length/
├── true-length      ELF 64-bit LSB pie executable, x86-64, stripped, 14,392 bytes
├── true_length.c    source (184 lines)
├── libc.so.6        provided libc
└── Makefile
```

The binary has PIE, NX and full RELRO (`BIND_NOW`) but no stack canary. The provided libc is the target libc. The archive password is the standard HTB zip password (`hackthebox`). The binary is not included in this public repository; the PoC expects a live target.

## 3. Vulnerability

The relevant code paths are:

```c
ssize_t reported = recv(channel[1], state.packet, STORED_BYTES, MSG_TRUNC);
```

`state.packet` is 256 bytes. With `MSG_TRUNC`, `recv()` returns the real length of the datagram while storing only 256 bytes. The return value is therefore the “true length”, not the amount written.

```c
if (write(STDOUT_FILENO, state.packet, reported) < 0)
```

`preview_packet()` writes that length from the 256-byte buffer. With a 512-byte packet this leaks past the array into the adjacent `pie_anchor` and `libc_anchor` pointers (and the zero-initialized tail).

```c
unsigned char normalized[128];
...
memcpy(normalized, state.packet, reported);
```

`normalized` is 128 bytes on the stack, but `reported` can be 512. The first 256 copied bytes are attacker-controlled; the rest are global data (`pie_anchor`, `libc_anchor`, `tail`). The saved return address is at offset 136 from `normalized` (buffer at `rbp-0x80`, saved RBP at `rbp`, return at `rbp+8`), so the first 256 bytes fully control the overflow.

The bug is a length-trust error: the return value of `MSG_TRUNC` is a datagram length, not a stored-bytes count. A single `min(reported, sizeof(normalized))` check, or rejecting packets larger than the destination, would prevent the overflow.

## 4. Leak

Use option 1 (Preview) with a 512-byte packet. The output after `preview follows` is 512 bytes:

| Offset | Value |
|---|---|
| 0–255 | the packet we sent |
| 256–263 | `pie_anchor` = `&main` |
| 264–271 | `libc_anchor` = `&puts` |
| 272–511 | zero tail |

The binary’s `main` is at offset `0x17f0` (`_start` passes it to `__libc_start_main`). The provided libc’s `puts` is at `0x87cc0`.

```
pie_base  = leak_pie  - 0x17f0
libc_base = leak_libc - 0x87cc0
```

A second leak of `read@got` (`0x3f98`) returned offset `0x11bb80`, matching the provided libc and confirming the base.

## 5. Exploitation

Option 2 (Normalize) with a 512-byte packet triggers the stack overflow. The first 256 bytes contain a ROP chain starting at offset 136. The working remote chain is:

```
136: pop rdi ; ret        libc+0x10c08d
144: /bin/sh              libc+0x1cb42f
152: ret                  libc+0x2882f   (stack alignment for system)
160: system               libc+0x58750
168: ret
```

The extra `ret` before `system` is required for the remote stack alignment; the same chain with only one `ret` did not spawn a shell on the target. The chain spawns `/bin/sh` as the `ctf` user. `/flag` is mode `0640 root:ctf`, so the shell can read it.

The public PoC takes the target host and port as arguments, builds the 512-byte packet, sends it as option 2, then runs `cat /flag` and a filesystem search. It does not include the target address or a hardcoded flag; the target flag is printed from the live spawn.

## 6. Verification

The public PoC was run against the spawn with the target host and port supplied. The shell returned:

```
REMOTE_PWNED
uid=999(ctf) gid=999(ctf) groups=999(ctf)
/home/ctf
...
-r--r----- 1 root ctf 49 ... flag
...
HTB{<redacted>}
```

The flag was captured and submitted. The public copy withholds the value and the target address; the local working record retains them.

## 7. Remediation

- Do not use the return value of `recv(..., MSG_TRUNC)` as a copy length into a smaller buffer. It reports the datagram length, not the number of bytes stored.
- Bound every copy with `min(reported, sizeof(dest))` and handle truncation explicitly; reject packets larger than the destination or use a correctly sized buffer.
- Separate “stored length” from “reported length” and validate both before use.
- Do not over-read and write adjacent pointers to the client; the preview leak handed over PIE/libc addresses. Use explicit, bounded output.
- Keep stack canaries enabled, and treat the missing canary as defense in depth; the primary bug is the unbounded copy.

## 8. Takeaway

The bug is a classic length-trust error: the relay stores one length and reports another. `MSG_TRUNC` is useful for learning the real length, but its return value must never be treated as the number of bytes written. A single `min(reported, sizeof(dest))` check would have prevented the stack overflow.
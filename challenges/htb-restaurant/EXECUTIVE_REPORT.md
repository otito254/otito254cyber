# Restaurant :  Executive Report
# HTB Easy pwn :  Stack Buffer Overflow → ret2libc → shell

## 1. Executive Summary

During an authorized practice session on Hack The Box's `Restaurant` challenge
(target `154.57.164.81:37726`, an Easy pwn binary named `restaurant`), we
exploited a stack buffer overflow in the `fill()` function, which reads
0x400 bytes into a 32-byte stack buffer with no canary. Using a ret2libc
chain over a single connection, we leaked the resolved `puts` address from the
GOT, computed the libc base, and called `system("/bin/sh")`, obtaining a shell
as the `ctf` user (uid 999). The challenge flag was captured:
**`HTB{r3turn_2_th3_r3st4ur4nt!}`**.

**Difficulty:** Easy (rated 4.9, 362 votes)
**XP Reward:** 260
**Assessment Status:** Complete: shell and flag captured.

---

## 2. Business Impact

| Impact Area | Assessment |
|---|---|
| **Integrity** | HIGH: arbitrary control of the program's execution flow (ROP chain) via a stack overflow; process can be made to call any function in libc. |
| **Confidentiality** | HIGH: interactive shell as `ctf`; ability to read files, enumerate the box, and exfiltrate data. |
| **Availability** | LOW: no denial-of-service required; the exploit spawns a shell and exits cleanly. |
| **Exploitability** | HIGH: non-PIE (fixed addresses) + no stack canary + NX makes a straightforward ret2libc viable; the only friction is stack alignment (trivially solved with a `ret` gadget). |

In a real-world context, a stack overflow with read-length > buffer-size and a
return-address reachable without a canary is a critical, remotely triggerable
code-execution weakness on any exposed service.

---

## 3. Technical Findings

### 3.1 Vulnerability
- `fill()`: `read(0, buf, 0x400)` where `buf` is a 32-byte stack buffer at `[rbp-0x20]`.
- Return address is at offset 40 from `buf`; everything after is attacker-controlled stack.
- `printf("Enjoy your %s\n", buf)` uses a fixed format (no format-string bug), so the primitive is a pure stack overflow.

### 3.2 Binary / libc facts enabling the exploit
- Non-PIE (code at fixed 0x400000) → known gadget/function addresses.
- No canary → overflow reaches the return address undetected.
- NX enabled → cannot execute shellcode on the stack; must use ROP/ret2libc.
- Full RELRO → GOT is read-only after startup, so we **read** `puts@got` for a libc leak but cannot overwrite it.
- Provided libc offsets: `puts`=0x80aa0, `system`=0x4f550, `/bin/sh`=0x1b3e1a.

### 3.3 Exploit chain
- Gadgets: `pop rdi; ret` @ 0x4010a3, `ret` (alignment) @ 0x400eec; `fill` @ 0x400e4a (re-entry).
- Stage 1: overflow → `puts(puts@got)` leak → re-enter `fill`.
- Stage 2: overflow → `system("/bin/sh")` with a leading `ret` to keep 16-byte stack alignment (required by `system`'s `movaps`; without it the process SIGSEGVs).

---

## 4. Exploitation Path (summary)

1. `fill` overflow with a ROP chain calling `puts(puts@got)`, then re-enter `fill`.
2. Leak the 6-byte resolved `puts` address (ends in `0x7f`), compute `libc_base`.
3. `fill` overflow with `system("/bin/sh")` (plus a `ret` for alignment).
4. Interactive shell as `ctf`; read the flag.

No privilege escalation beyond the service's own user was needed: the shell runs as `ctf` (uid 999), which is the challenge's intended access level.

---

## 5. Remediation Recommendations

1. **Bound the read:** replace `read(0, buf, 0x400)` with a length that cannot exceed the buffer (e.g. `read(0, buf, sizeof(buf)-1)` or a checked `memcpy`/`fgets`), and null-terminate.
2. **Enable a stack canary** (`-fstack-protector-strong`) to detect overflows that reach the return address.
3. **Build PIE** (`-fPIE -pie`) so code/PLT addresses are randomized, defeating non-PIE leak/reuse.
4. **Full/partial RELRO is fine** for this, but consider `-Wl,-z,relro,-z,now` (already Full RELRO) and keeping libc patched.
5. **Stack alignment:** not a fix, but note that robust libc calls rely on proper ABI alignment; any hand-rolled ROP must preserve it (add a `ret` when needed).
6. **Defense in depth:** run the service as an unprivileged user with least privilege and a seccomp/AppArmor profile to limit what a shell can do.

---

## 6. Conclusion

The `Restaurant` challenge demonstrates a classic, fully exploited stack-buffer-overflow → ret2libc path. With non-PIE, no canary, and NX, a two-stage leak-then-`system("/bin/sh")` chain yields an interactive shell and the flag. The flag **`HTB{r3turn_2_th3_r3st4ur4nt!}`** was captured as `ctf`, completing the challenge.

**Assessment complete.**

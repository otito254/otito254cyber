# Suspicious Threat :  Executive Report
# HTB Easy Forensics / Userland Rootkit Lab

## 1. Executive Summary

During an authorized assessment of the target host `154.57.164.75:39185` (credentials `root:hackthebox`), the SSH service exhibited abnormal library-linking behavior and critical directories appeared missing despite confirmed existence. Investigation confirmed a **userland rootkit** installed through the dynamic linker preload mechanism (`/etc/ld.so.preload`), which injects a malicious shared object (`libc.hook.so.6`) into every process on the system.

The rootkit hooks `readdir`, `readdir64`, and `fopen` to conceal a directory named `pr3l04d_` and its own configuration file (`ld.so.preload`) from all standard administrative tools. A challenge flag was recovered from within the hidden directory: **`HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`**.

**Difficulty:** Easy (rated 4.5 / user-voted Easy)
**XP Reward:** 260
**Assessment Status:** Complete :  flag captured.

---

## 2. Business Impact

| Impact Area | Assessment |
|---|---|
| **Integrity** | HIGH :  System binaries and library resolution are subverted; `ls`, `cat`, `find`, and even the SSH daemon itself cannot be trusted to report accurate filesystem state. |
| **Confidentiality** | MEDIUM :  Hidden directories can store exfiltrated data, credentials, or additional tooling invisible to administrators. |
| **Availability** | LOW :  No denial of service observed; linking errors are noisy but non-fatal. |
| **Detectability** | HIGH to standard tools :  All user-mode enumeration (`ls`, `find`, `stat`) is filtered; only kernel-level or raw-syscall enumeration reveals the truth. |

The rootkit is **userland-only** (no kernel module, no SSDT/DKOM), which limits its stealth: it cannot hide from raw `getdents64` syscalls, `/proc/*/maps` inspection, or offline filesystem analysis.

---

## 3. Technical Findings

### 3.1 Persistence Mechanism
`/etc/ld.so.preload` contained:
```
/lib/x86_64-linux-gnu/libc.hook.so.6
```
The GNU dynamic linker (`ld.so`) loads this library into every dynamically linked executable at process start, before `main()`. This is the single point of compromise.

### 3.2 Malicious Library (`libc.hook.so.6`)
- **Source:** `hider.c` (per embedded build path)
- **Hooked functions:** `readdir`, `readdir64`, `fopen`
- **Trampolines:** `orig_readdir`, `orig_readdir64`, `orig_fopen` resolved via `dlsym(RTLD_NEXT, ...)` and cached in `.bss`
- **Hidden names (`.rodata`):** `pr3l04d_`, `ld.so.preload`

Hook logic: each intercepted `readdir`/`readdir64` call forwards to the real libc function, then compares the returned `d_name` against the hide-list. Matches are skipped (the next entry is returned instead), so the directory and the preload config never appear in `ls`, `find`, or any GUI/file-manager output.

### 3.3 Symptom Correlation
| Observed Symptom | Explanation |
|---|---|
| "Strange library linking errors" | Rogue `.so` preloaded into every process via `/etc/ld.so.preload`. |
| "Critical folders missing despite confirmed existence" | Hooked `readdir` filters out `pr3l04d_` from directory listings. |
| `ld.so.preload` appears empty/inaccessible | Hooked `fopen` filters the preload config file itself. |

---

## 4. Exploitation Path

Because the target provided only `python3` (no `gcc`, `strace`, `strings`, `readelf` on-host), analysis was performed by downloading the `.so` locally and inspecting it with `readelf`/`objdump`. The bypass was executed on-target via raw syscalls:

1. Download `libc.hook.so.6` via `scp` to an analysis host.
2. Confirm hooks and hidden strings via `readelf -sW`, `objdump -T`, `objdump -s -j .rodata`, `objdump -d`.
3. Upload a Python solver using `ctypes` to issue raw `getdents64` / `open` / `read` syscalls, bypassing the hooked libc PLT entirely.
4. Raw listing of `/var` surfaced the hidden directory `/var/pr3l04d_`.
5. Raw read of `/var/pr3l04d_/flag.txt` returned `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`.

No privilege escalation was required :  the SSH credentials already granted root.

---

## 5. Remediation Recommendations

1. **Immediate containment:**
   ```bash
   echo -n > /etc/ld.so.preload
   rm -f /lib/x86_64-linux-gnu/libc.hook.so.6
   ```
2. **Verify restoration:**
   ```bash
   ldd /bin/ls          # libc.hook.so.6 must be absent
   cat /etc/ld.so.preload  # must be empty
   ls /var              # pr3l04d_ must now list
   ```
3. **Restart affected services** (sshd, cron, any long-running daemons) so the rogue library is unmapped from existing processes.
4. **Audit `/etc/ld.so.preload` integrity** going forward; it should be empty on hardened hosts. Consider file-integrity monitoring (AIDE/tripwire) on this path.
5. **Scan for additional rogue `.so` files** in trusted library paths (`/lib`, `/usr/lib`, `/lib/x86_64-linux-gnu`).

---

## 6. Conclusion

The lab demonstrates a classic userland rootkit: minimal footprint (one `.so` + one preload entry), high impact on trust of administrative tooling, and straightforward defeat via raw kernel syscalls. The flag **`HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`** was successfully captured, completing the challenge.

**Assessment complete.**

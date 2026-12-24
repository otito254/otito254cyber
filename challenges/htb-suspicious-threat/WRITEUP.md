# Suspicious Threat :  WRITEUP.md
# HTB Easy Forensics / Userland Rootkit Lab :  Technical Deep-Dive

**Target:** `154.57.164.75:39185`
**Credentials:** `root:hackthebox`
**Flag:** `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`
**Difficulty:** Easy (4.5)
**XP:** 260

---

## 1. Recon & Initial Access

Connected via SSH with the provided credentials:

```bash
sshpass -p hackthebox ssh -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null -p 39185 root@154.57.164.75
```

Host details:
- `uid=0(root)` :  already root, no privesc needed.
- Kernel `6.18.24-talos`, x86_64, containerized (overlay root, containerd mount).
- Only `python3` available; no `gcc`, `strace`, `ltrace`, `readelf`, `objdump`, `strings`, `file`, `find` on-target.

First anomaly: `ldd /bin/ls` shows `/lib/x86_64-linux-gnu/libc.hook.so.6` loading before real `libc.so.6`. Second anomaly: `cat /etc/ld.so.preload` confirms the preload entry. These two findings together are diagnostic of a userland rootkit.

---

## 2. Rootkit Mechanism

### 2.1 `/etc/ld.so.preload`

The GNU C Library dynamic linker reads `/etc/ld.so.preload` at startup and loads each listed shared object into **every** dynamically linked process, before `main()`. On this host:

```
/etc/ld.so.preload -> /lib/x86_64-linux-gnu/libc.hook.so.6
```

This single file is the persistence mechanism. Every new process (`ls`, `cat`, `sshd`, `python3`) maps the rogue library.

### 2.2 Library Analysis (offline)

Copied the library locally and inspected:

```bash
readelf -sW libc.hook.so.6
objdump -T libc.hook.so.6
objdump -s -j .rodata libc.hook.so.6
objdump -d libc.hook.so.6
```

**Dynamic symbols:**
- `readdir`, `readdir64`, `fopen` :  exported hooks
- `orig_readdir`, `orig_readdir64`, `orig_fopen` :  cached real-function pointers (`.bss`)
- Unresolved PLT: `strcmp`, `strstr`, `dlsym`, `__errno_location`

**`.rodata` strings:**
```
readdir.pr3l04d_
ld.so.preload
readdir64
fopen
```

### 2.3 Hook Logic (`readdir`, `readdir64`)

Disassembly of `readdir` (0x1139):

1. On first call, `dlsym(RTLD_NEXT, "readdir")` resolves the real libc `readdir`, stored in `orig_readdir`.
2. Loop: call real `readdir(dirp)`, get `struct dirent *`.
3. `d_name` is at `entry + 0x13` (offset 19). Compare against:
   - `pr3l04d_` (at `.rodata + 0x2008`)
   - `ld.so.preload` (at `.rodata + 0x2011`)
4. If a match → `strcmp` returns 0 → `je` skips to next `readdir` call (the hidden entry is never returned to the caller).
5. Otherwise → return the entry normally.

`readdir64` is an identical copy (0x11e0) using `orig_readdir64`. `fopen` is similarly hooked to hide `ld.so.preload` when opened by name.

**Consequence:** Any tool using libc (`opendir`/`readdir`/`fopen`) sees a sanitized filesystem. `ls /var` omits `pr3l04d_`; `cat /etc/ld.so.preload` appears empty.

---

## 3. Why Standard Enumeration Fails

| Tool | Mechanism | Result under hook |
|---|---|---|
| `ls` | `opendir`/`readdir` | `pr3l04d_` filtered out |
| `find` | `opendir`/`readdir` | `pr3l04d_` filtered out |
| `cat /etc/ld.so.preload` | `fopen`/`fread` | `ld.so.preload` name filtered → appears empty or fails |
| `ldd` | dynamic linker | Shows rogue lib (the one thing *not* hidden) |
| `ps`/`/proc` | `getdents64` on `/proc` | Not hooked at syscall level; process list is honest |

Only **4 PIDs** exist (1, 7, 146, 157) :  no hidden process. The hiding is purely filesystem/directory-level via `readdir`.

---

## 4. Bypass: Raw Syscall Enumeration

Since `python3` is the only tool and it is itself linked against libc, its *wrappers* (`os.listdir`, `open`) are subverted. The fix: issue raw syscalls through `ctypes.CDLL(None)` (`libc` handle = main program), which bypasses the PLT/GOT entirely.

### Syscalls used
- `openat(AT_FDCWD, path, O_RDONLY\|O_DIRECTORY)` → fd
- `getdents64(fd, buf, len)` → raw `linux_dirent64` records
- `open(path, O_RDONLY)` → fd
- `read(fd, buf, len)` → file bytes
- `close(fd)`

### `linux_dirent64` layout (x86_64)
| Offset | Size | Field |
|---|---|---|
| 0 | u64 | `d_ino` |
| 8 | u64 | `d_off` |
| 16 | u16 | `d_reclen` |
| 18 | u8 | `d_type` |
| 19 | char[] | `d_name` (null-terminated) |

### Solver (`enum2.py`)

```python
import ctypes

libc = ctypes.CDLL(None, use_errno=True)
SYS_getdents64 = 217
SYS_openat = 257
SYS_close = 3
SYS_read = 0
SYS_open = 2
AT_FDCWD = -100
O_RDONLY = 0
O_DIRECTORY = 0o200000

buf = ctypes.create_string_buffer(65536)

def raw_listdir(path):
    fd = libc.syscall(SYS_openat, AT_FDCWD, path.encode(), O_RDONLY | O_DIRECTORY, 0)
    if fd < 0:
        return [("OPEN_FAIL", ctypes.get_errno())]
    out = []
    while True:
        n = libc.syscall(SYS_getdents64, fd, buf, len(buf))
        if n is None or n <= 0:
            break
        i = 0
        while i < n:
            d_reclen = ctypes.c_uint16.from_buffer_copy(buf.raw, i + 16).value
            d_type = buf.raw[i + 18]
            name = buf.raw[i + 19:i + d_reclen].split(b"\x00")[0].decode(errors="replace")
            out.append((d_type, name))
            if d_reclen == 0:
                break
            i += d_reclen
    libc.syscall(SYS_close, fd)
    return out

def raw_read(path, limit=200000):
    fd = libc.syscall(SYS_open, path.encode(), O_RDONLY, 0)
    if fd < 0:
        return f"OPEN_FAIL errno={ctypes.get_errno()}"
    data = b""
    while len(data) < limit:
        chunk = ctypes.create_string_buffer(4096)
        n = libc.syscall(SYS_read, fd, chunk, 4096)
        if n <= 0:
            break
        data += chunk.raw[:n]
    libc.syscall(SYS_close, fd)
    return data
```

Execution flow:

```bash
scp -P 39185 enum2.py root@154.57.164.75:/tmp/enum2.py
ssh -p 39185 root@154.57.164.75 'python3 /tmp/enum2.py'
```

### 4.1 Results

Raw listing of `/` and `/var` (note `pr3l04d_` is visible via syscalls but invisible to `ls`):

```
/var
  DIR 'pr3l04d_'          <-- hidden directory
```

Reading `/var/pr3l04d_/flag.txt` via raw `open`/`read`:

```
b'HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}\n'
```

---

## 5. Verification of Hook Disablement (remediation)

```bash
echo -n > /etc/ld.so.preload
rm -f /lib/x86_64-linux-gnu/libc.hook.so.6
ldd /bin/ls          # libc.hook.so.6 must not appear
ls /var              # pr3l04d_ must now appear
cat /etc/ld.so.preload  # empty
```

Existing processes (sshd, python3 already running) still have the library mapped until restarted; new processes load clean.

---

## 6. Key Takeaways

1. `/etc/ld.so.preload` is a powerful, silent persistence mechanism :  audit it on every host.
2. A userland rootkit can make a directory "missing despite confirmed existence" by hooking `readdir`/`readdir64`.
3. **Never trust libc-based tools on a compromised host.** Raw `getdents64`/`open`/`read` syscalls defeat `readdir`/`fopen` hooks.
4. The rootkit was userland-only (no kernel module), so raw syscall enumeration and `/proc/*/maps` inspection reliably revealed the truth.
5. The flag `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}` resides in `/var/pr3l04d_/flag.txt`, accessible only through the bypass.

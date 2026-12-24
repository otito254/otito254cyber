# Suspicious Threat :  RUNBOOK.md
# HTB Easy Forensics / Userland Rootkit Lab

**Target:** `154.57.164.75:39185`
**Credentials:** `root:hackthebox`
**Flag:** `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`
**Status:** SOLVED

---

## 1. Situation

The challenge SSH server reports "strange library linking errors" and "critical folders seem to be missing despite their confirmed existence." This is the classic signature of a **userland rootkit** installed via `/etc/ld.so.preload`, which forces a malicious shared object into every dynamically linked process on the system.

The rootkit interposes libc functions (`readdir`, `readdir64`, `fopen`) to hide specific directory entries (notably `pr3l04d_` and `ld.so.preload` itself) from all standard tools (`ls`, `cat`, `find`, etc.).

---

## 2. Initial Access

```bash
sshpass -p hackthebox ssh -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null -p 39185 root@154.57.164.75
```

Confirm root:

```bash
id
# uid=0(root) gid=0(root) groups=0(root)
```

---

## 3. Detection :  Confirm the Rootkit

### 3.1 Check `/etc/ld.so.preload`

```bash
cat /etc/ld.so.preload
# /lib/x86_64-linux-gnu/libc.hook.so.6
```

Any entry here means **every** dynamically linked binary loads that `.so` at startup.

### 3.2 Inspect `ldd` output of a trusted binary

```bash
ldd /bin/ls
# linux-vdso.so.1
# /lib/x86_64-linux-gnu/libc.hook.so.6      <-- rogue lib loaded FIRST
# libselinux.so.1
# libc.so.6
# libpcre2-8.so.0
# /lib64/ld-linux-x86-64.so.2
```

The rogue library loads before real libc :  confirmation of userland hooking.

### 3.3 Symptom: missing folders despite existence

Standard `ls` shows nothing unusual, but the scenario promises hidden directories. This is the red-team signal: **do not trust any libc-based tool on this host.** `ls`, `cat`, `find`, and even `sshd`/`python3` itself are all linked against the hooked library.

---

## 4. Analysis :  Reverse the Hook Library

Download the library for offline analysis:

```bash
mkdir -p /home/scop/.hermes/cache/scratch/htb-suspicious-threat
sshpass -p hackthebox scp -P 39185 \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    root@154.57.164.75:/lib/x86_64-linux-gnu/libc.hook.so.6 \
    /home/scop/.hermes/cache/scratch/htb-suspicious-threat/libc.hook.so.6
```

Inspect symbols:

```bash
readelf -sW libc.hook.so.6
objdump -T libc.hook.so.6
```

Key exported hooks:
- `readdir`  :  filters directory entries
- `readdir64` :  filters directory entries (64-bit)
- `fopen`    :  filters file opens

Internal data:
- `orig_readdir`, `orig_readdir64`, `orig_fopen` :  trampolines to real libc via `dlsym(RTLD_NEXT, ...)`

Read-only data (`.rodata`) reveals the hidden names:
```
readdir.pr3l04d_    <- directory name hidden
ld.so.preload       <- preload file hidden
readdir64
fopen
```

### 4.1 Disassembly logic (readdir / readdir64)

1. Resolve the real `readdir`/`readdir64` via `dlsym` on first call, cache in `orig_readdir*`/`orig_readdir64*`.
2. Loop calling the real `readdir`.
3. For each result, compare `d_name` (at `entry + 0x13`) against:
   - `pr3l04d_`  → skip (return next entry)
   - `ld.so.preload` → skip (return next entry)
4. Return non-matching entries normally.

This is why `ls /` never shows `pr3l04d_` and why `cat /etc/ld.so.preload` appears empty/truncated :  the hook hides both the directory and its own configuration file.

---

## 5. Bypass :  Raw Syscall Enumeration

Because every libc wrapper is subverted, enumerate via **raw `getdents64` / `open` / `read` syscalls** using `python3` + `ctypes` (the only interpreter present on target). Raw syscalls do not go through the hooked PLT/GOT.

### Solver script (`enum2.py`)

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

Transfer and run on target:

```bash
sshpass -p hackthebox scp -P 39185 enum2.py root@154.57.164.75:/tmp/enum2.py
sshpass -p hackthebox ssh -p 39185 root@154.57.164.75 'python3 /tmp/enum2.py'
```

Result: raw listing of `/var` reveals the hidden directory:

```
==================== /var
...
DIR 'pr3l04d_'          <-- invisible to ls
...
```

Reading `/var/pr3l04d_/flag.txt` via raw `open`/`read`:

```
b'HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}\n'
```

---

## 6. Remediation

Remove the persistence mechanism so the rootkit does not reload on new processes:

```bash
# 1. Remove the preload entry
echo -n > /etc/ld.so.preload

# 2. Remove the rogue library
rm -f /lib/x86_64-linux-gnu/libc.hook.so.6

# 3. Clear the dynamic linker cache (forces re-resolution)
ldconfig   # if available; otherwise restart affected services

# 4. Verify
ldd /bin/ls          # libc.hook.so.6 must no longer appear
cat /etc/ld.so.preload  # must be empty
ls /var              # pr3l04d_ must now be visible
```

> **Note:** Because `/etc/ld.so.preload` affects all newly exec'd processes, existing shells/sshd already have the library mapped. Removing the file protects *new* sessions; a full service restart (or host reboot) clears it from running processes.

---

## 7. Key Lessons

| Symptom | Root Cause | Detection | Bypass |
|---|---|---|---|
| Library linking errors | `/etc/ld.so.preload` forces rogue `.so` into every process | `cat /etc/ld.so.preload`, `ldd /bin/ls` | Raw syscalls / static binary |
| Missing folders | Hooked `readdir`/`readdir64` filter `pr3l04d_` | `readelf -sW`, `objdump -d` the `.so` | `getdents64` via `ctypes` |
| Hidden rootkit config | Hooked `fopen` filters `ld.so.preload` | `.rodata` strings, disassembly | Raw `open`/`read` |

**Trust nothing linked to libc on a compromised host; enumerate through the kernel ABI directly.**

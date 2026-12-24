# Suspicious Threat :  POC.md
# Working Exploit / Solver :  Userland Rootkit Bypass

**Target:** `154.57.164.75:39185`
**Credentials:** `root:hackthebox`
**Flag:** `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`

---

## 1. Principle

The lab installs a userland rootkit via `/etc/ld.so.preload`, preloading `libc.hook.so.6` into every process. That library hooks `readdir`/`readdir64`/`fopen` to hide `pr3l04d_` and `ld.so.preload` itself from all libc-based tools (`ls`, `cat`, `find`, etc.).

Because all standard tools are subverted, the proof of concept bypasses libc entirely by issuing **raw `getdents64`, `open`, and `read` syscalls** through `python3` + `ctypes` :  the only interpreter present on target.

---

## 2. Prerequisites

- SSH access: `sshpass -p hackthebox ssh -p 39185 root@154.57.164.75`
- `python3` on target (confirmed; it is the only tool available)
- `sshpass`/`scp` on the attack host

No compilation is required on target (no `gcc`).

---

## 3. Solver Script

Save locally as `solve.py`, then `scp` to target and run:

```python
#!/usr/bin/env python3
"""
Suspicious Threat POC :  bypass userland rootkit via raw syscalls.

The target preloads /lib/x86_64-linux-gnu/libc.hook.so.6 via
/etc/ld.so.preload, hooking readdir/readdir64/fopen to hide the
directory 'pr3l04d_' and 'ld.so.preload' from all libc-based tools.

This script bypasses the hook by using raw getdents64/open/read
syscalls via ctypes, enumerating the filesystem and reading the flag.
"""
import ctypes
import sys

libc = ctypes.CDLL(None, use_errno=True)

# x86_64 syscall numbers
SYS_getdents64 = 217
SYS_openat = 257
SYS_close = 3
SYS_read = 0
SYS_open = 2

AT_FDCWD = -100
O_RDONLY = 0
O_DIRECTORY = 0o200000

DT_DIR = 4
DT_REG = 8

buf = ctypes.create_string_buffer(65536)


def raw_listdir(path):
    """List a directory via raw getdents64, bypassing hooked readdir."""
    fd = libc.syscall(SYS_openat, AT_FDCWD, path.encode(), O_RDONLY | O_DIRECTORY, 0)
    if fd < 0:
        print(f"[-] openat({path}) failed errno={ctypes.get_errno()}")
        return []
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
    """Read a file via raw open/read, bypassing hooked fopen."""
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


TYPE_NAME = {DT_DIR: "DIR", DT_REG: "REG"}


def main():
    print("[*] Enumerating /var via raw getdents64 ...")
    for dtype, name in raw_listdir("/var"):
        print(f"    {TYPE_NAME.get(dtype, dtype):4} {name}")

    flag_path = "/var/pr3l04d_/flag.txt"
    print(f"[*] Reading {flag_path} via raw open/read ...")
    data = raw_read(flag_path)

    if isinstance(data, bytes):
        print(f"[+] Flag recovered:\n    {data.decode(errors='replace')}")
    else:
        print(f"[-] Failed to read flag: {data}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

---

## 4. Execution

```bash
# On attack host
scp -P 39185 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    solve.py root@154.57.164.75:/tmp/solve.py

# On target
sshpass -p hackthebox ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -p 39185 root@154.57.164.75 'python3 /tmp/solve.py'
```

Expected output:

```
[*] Enumerating /var via raw getdents64 ...
    DIR .
    DIR ..
    ...
    DIR pr3l04d_          <-- hidden from ls, visible via raw syscall
    ...
[*] Reading /var/pr3l04d_/flag.txt via raw open/read ...
[+] Flag recovered:
    HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}
```

---

## 5. Offline Rootkit Analysis (verification)

On the attack host, confirm the hook by inspecting the downloaded `.so`:

```bash
scp -P 39185 root@154.57.164.75:/lib/x86_64-linux-gnu/libc.hook.so.6 ./

readelf -sW libc.hook.so.6
# Exports: readdir, readdir64, fopen ; trampolines: orig_readdir*, orig_fopen

objdump -s -j .rodata libc.hook.so.6
# Strings: readdir.pr3l04d_  ld.so.preload  readdir64  fopen

objdump -d libc.hook.so.6 | sed -n '/<readdir>:/,/ret/p'
# Logic: dlsym(RTLD_NEXT,"readdir")->orig; loop real readdir; strcmp d_name vs
# "pr3l04d_" and "ld.so.preload"; skip (je) on match.
```

---

## 6. Remediation

```bash
# Remove persistence
echo -n > /etc/ld.so.preload
rm -f /lib/x86_64-linux-gnu/libc.hook.so.6

# Verify (new processes only; restart sshd for running sessions)
ldd /bin/ls          # libc.hook.so.6 must be absent
cat /etc/ld.so.preload  # empty
ls /var              # pr3l04d_ now visible
```

---

## 7. Result

**Flag captured:** `HTB{Us3rL4nd_R00tK1t_R3m0v3dd!}`

The POC demonstrates that userland rootkits hooking libc are defeated by raw kernel syscall enumeration :  `ls` and `cat` lie, but `getdents64` tells the truth.

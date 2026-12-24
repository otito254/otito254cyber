# HTB Cyberpsychosis :  Technical Write-up

## Overview
Cyberpsychosis is an Easy (4.9★, 260 XP) reverse-engineering / kernel rootkit
challenge. The target `154.57.164.73:34653` exposes a QEMU SeaBIOS/iPXE serial
console running a busybox `/bin/sh`. Attackers implanted the `diamorphine` LKM
rootkit, which hides data and itself. Goal: disarm the rootkit and find the
hidden flag.

## Artifact analysis :  `diamorphine.ko`
- Source: `a12c733d-c848-4c87-8143-61b00f2cc43c.zip` (password: `hackthebox`)
  → `rev_cyberpsychosis/diamorphine.ko` (306,912 bytes)
- Type: ELF64 relocatable x86-64, not stripped
- BuildID: `e6a635e5bd8219ae93d2bc26574fff42dc4e1105`
- Vermagic: `5.15.0-82-generic` (matches target kernel)
- Author: m0nad (BSD/GPL)

### Key symbols (readelf / objdump)
`init_module`, `cleanup_module`, `hacked_getdents`, `hacked_getdents64`,
`hacked_kill`, `module_hide`, `find_task`, `give_root`

### Magic / hide prefix
String `"psychosis"` = little-endian `0x69736f6863797370`, loaded via `movabs`
and compared against directory-entry names in `hacked_getdents`/`hacked_getdents64`.
Any entry whose first 8 bytes equal `psychosi` and 9th byte equals `s` is
removed from `readdir` output.

### Backdoor signals (`hacked_kill`)
| Signal | Effect |
|--------|--------|
| 31 (`0x1f`) | Toggle `PF_INVISIBLE` on a task (hide/unhide process) |
| 46 (`0x2e`) | Toggle `module_hide` (show/hide module in `/proc/modules`) |
| 64 (`0x40`) | `give_root` :  zeroes `uid/gid/suid/fsuid` of target task → root |

### Rootkit lifecycle
- `init_module`: disables write protection (`mov cr0`), hooks `sys_call_table`
  entries for `getdents64`/`getdents`/`kill`, stores originals, re-enables WP.
- `cleanup_module`: restores original syscall pointers, re-enables WP.

## Target enumeration
The serial console is unreliable: long lines are mangled, `/dev/null` is not
writable, `exit` panics the kernel, and the VM reboots between connections (may
boot different kernels). Reliable access: wait ~25s after connect, then send
short single commands.

Connection:
```
(sleep 25; printf 'id\nuname -r\n') | nc -w 40 154.57.164.73 34653
```

## Discovery of the hidden data
The rootkit hides `/opt/psychosis/` (name starts with `psychosis`), so `ls` and
`find` do not list it while the `getdents` hook is active. Direct path access
bypasses `getdents`:

```
cat /opt/psychosis          → "Is a directory"   (proves existence)
cat /opt/psychosis/flag.txt → HTB{...}
```

`/opt/psychosis/` contains:
- `diamorphine.ko` (306,912 bytes :  identical to the extracted artifact)
- `flag.txt` (73 bytes, world-readable)

## Flag
`HTB{N0w_Y0u_C4n_S33_m3_4nd_th3_r00tk1t_h4s_b33n_sUcc3ssfully_d3f34t3d!!}`

## Disarm (rootkit removal)
On a `5.15.0-82-generic` boot:
1. `kill -64 $$` → `give_root` (uid 0)
2. `kill -46 $$` → unhide module (appears in `/proc/modules`)
3. `rmmod diamorphine` → `cleanup_module` restores hooked syscalls

Note: the serial-shell root context has `CapEff: 0` (no `CAP_SYS_MODULE`), so
`rmmod` returns `EPERM`. The flag is still retrievable by direct path regardless
of whether the hook is active.

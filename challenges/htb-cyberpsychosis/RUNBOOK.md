# HTB Cyberpsychosis :  Runbook (Operational Guide)

## Objective
Disarm the diamorphine LKM rootkit and retrieve the hidden flag from the target
`154.57.164.73:34653` (QEMU SeaBIOS/iPXE serial console, busybox `/bin/sh`).

## Target constraints
- Shell is busybox `/bin/sh` on a serial console; `exit` panics the kernel
  ("Attempted to kill init") :  **never run `exit`**; reconnect via `nc` instead.
- `/dev/null` is not writable :  avoid redirections to `/dev/null`.
- Long command lines are mangled by the serial shell :  use short, single commands
  per `nc` connection.
- One `nc` connection at a time; the VM needs boot time between connections.
- The VM reboots between connections and may boot different kernels; the rootkit
  (`diamorphine.ko`, vermagic `5.15.0-82-generic`) only hides data when the
  hooked `getdents` is active on a `5.15` kernel.

## Connection method
Wait ~25s after the TCP connect for the VM to reach a shell prompt, then send
short commands (one per line, < 80 chars):

    (sleep 25; printf 'id\nuname -r\n') | nc -w 40 154.57.164.73 34653

## Rootkit behavior (diamorphine, m0nad LKM)
- Magic/hide prefix: `psychosis` (`0x69736f6863797370`)
- Hooks `getdents` / `getdents64` / `kill`; self-hides via `module_hide`
- Backdoor signals (delivered via `kill -<sig> <pid>`):
  - `64` → `give_root` (zeroes creds of the target task → uid 0)
  - `46` → `module_hide` toggle (show/hide module in `/proc/modules`)
  - `31` → toggle `PF_INVISIBLE` on a task
- Hides any filesystem entry whose name starts with `psychosis` from
  `readdir`/`getdents`. Such entries are still reachable by direct path
  (`open`/`cat` bypass `getdents`).

## Solution steps
1. Connect to `154.57.164.73:34653` via `nc`; wait ~25s for the shell.
2. Confirm kernel is `5.15.0-82-generic` (matches rootkit vermagic).
3. Locate the hidden directory: `cat /opt/psychosis` → "Is a directory" proves
   `/opt/psychosis` exists but is hidden from `ls`/`find` while the hook is active.
4. Read the flag: `cat /opt/psychosis/flag.txt`.
5. (Optional) Disarm: on a `5.15` boot, `kill -64 $$` to become root, then
   `kill -46 $$` to unhide the module, then `rmmod diamorphine` to restore the
   hooked syscalls (requires `CAP_SYS_MODULE`, which the serial-shell uid-0
   context lacks :  `CapEff: 0` :  so `rmmod` returns EPERM; the data is still
   retrievable by direct path).

## Flag
`HTB{N0w_Y0u_C4n_S33_m3_4nd_th3_r00tk1t_h4s_b33n_sUcc3ssfully_d3f34t3d!!}`

## Key files
- `/home/scop/.hermes/cache/scratch/htb-cyberpsychosis/rev_cyberpsychosis/diamorphine.ko` :  extracted rootkit
- `disasm.txt` :  objdump disassembly
- `/opt/psychosis/flag.txt` (on target) :  the flag
- `/opt/psychosis/diamorphine.ko` (on target) :  implanted rootkit copy

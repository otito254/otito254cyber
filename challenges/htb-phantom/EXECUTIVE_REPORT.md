# HTB Sherlock :  Phantom :  Executive Report

## Engagement
- Sherlock: Phantom (Easy, 591 XP) :  memory forensics / rootkit analysis
- Asset: Linux server, Ubuntu 6.8.0-87-generic
- Evidence: `dump_srv.mem` (~6.9 GB RAM capture) + Volatility 3 symbol table
- Analyst tooling: Volatility 3 v2.28.2 on Parrot OS

## Summary
A kernel rootkit named **singularity** was loaded into memory at **2490.473832 seconds since boot** by task PID **2669** (insmod, since exited). It is an out-of-tree, unsigned module (taints: `OOT_MODULE,UNSIGNED_MODULE`) hidden from the normal module list (`lsmod`) :  discoverable only via hidden-module scanning.

The rootkit hooks **82 kernel functions via ftrace** plus one kernel tracepoint (`sched_process_fork`), all dispatching to a centralized callback at `0xffffc0b3aac0`. Hooked functions include `tcp4_seq_show` (hides IPv4 network connections from `/proc/net/tcp`), all five `getdents`/`getdents64` variants (hides files/directories), and `icmp_rcv` (ICMP-based covert command channel).

Network: a command-and-control (C2) channel exists to **192.168.200.164:8081**, used by three compromised root `bash` reverse-shell processes (**PIDs 2693, 2695, 2698**).

Privilege escalation: environment variable `OPERATOR=access` is set on `bash` PID 2792 :  a likely escalation trigger.

## Indicators of Compromise (IOCs)
| Type | Value |
|---|---|
| Kernel module | singularity (hidden, 0xffffc0b42640, 0x19000 bytes) |
| Module taints | OOT_MODULE, UNSIGNED_MODULE |
| Load timestamp | 2490.473832 s since boot |
| Loading task PID | 2669 |
| Central callback | 0xffffc0b3aac0 |
| Hooked tracepoint | sched_process_fork |
| Ftrace hooks | 82 (incl. tcp4_seq_show, icmp_rcv, getdents/getdents64 x5) |
| C2 IP | 192.168.200.164 |
| C2 port | 8081 |
| Compromised bash PIDs | 2693, 2695, 2698 |
| Priv-esc env var | OPERATOR=access (bash 2792) |

## Recommended actions
1. Isolate the host; preserve the memory dump for deeper analysis.
2. Unload/block the `singularity` module and remove its on-disk artifact.
3. Kill PID 2693/2695/2698; investigate SSH login that spawned them.
4. Hunt for `OPERATOR=access` and setuid binaries honoring it.
5. Re-image and rebuild from known-good media; re-apply kernel signing/enforcement.

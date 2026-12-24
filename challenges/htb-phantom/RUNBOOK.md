# HTB Sherlock :  Phantom :  Runbook

Target: Linux memory dump (`dump_srv.mem`, ~6.9 GB), Ubuntu 6.8.0-87-generic
Symbols: `Ubuntu_6.8.0-87-generic.json` (Volatility 3 ISF)
Tooling: Volatility 3 Framework 2.28.2 (`vol`) on Parrot OS
Working dir: `/home/scop/htb-phantom/extract/phantom`
Symbol dir: `/home/scop/htb-phantom/symbols`

## Volatility command template
```
export PATH="$HOME/.local/bin:$PATH"
cd /home/scop/htb-phantom/extract/phantom
vol -q -f dump_srv.mem -s /home/scop/htb-phantom/symbols <PLUGIN> > <PLUGIN>.out 2>&1
```

## Answers
| # | Question | Answer |
|---|----------|--------|
| 1 | Hidden kernel module name | singularity |
| 2 | Kernel taint flags (comma-separated, alphabetical) | OOT_MODULE, UNSIGNED_MODULE |
| 3 | Module load time (seconds since boot) | 2490.473832 |
| 4 | PID of process that loaded the module | 2669 |
| 5 | Hooked kernel tracepoint | sched_process_fork |
| 6 | C2 server IP address | 192.168.200.164 |
| 7 | C2 server port | 8081 |
| 8 | Compromised bash PIDs (ascending) | 2693,2695,2698 |
| 9 | Number of hooks installed | 82 |
| 10 | Function hooked to hide IPv4 connections | tcp4_seq_show |
| 11 | getdents syscall variants hooked | 5 |
| 12 | Function hooked for ICMP covert channel | icmp_rcv |
| 13 | Centralized callback function address | 0xffffc0b3aac0 |
| 14 | Suspicious privilege-escalation env var value | access |

## Key plugins used
- `linux.hidden_modules` :  found hidden module `singularity` (0xffffc0b42640, 0x19000 bytes, taints OOT_MODULE,UNSIGNED_MODULE)
- `linux.kmsg` :  module load timestamp + loading task PID
- `linux.tracing.tracepoints.CheckTracepoints` :  sched_process_fork hook
- `linux.tracing.ftrace.CheckFtrace` :  82 ftrace hooks, central callback 0xffffc0b3aac0
- `linux.sockscan` :  C2 socket 192.168.200.164:8081
- `linux.lsof` :  compromised bash PIDs 2693/2695/2698 (socket fds)
- `linux.envars` :  OPERATOR=access on bash 2792

## Notes
- `linux.module_extract` failed on the hidden module struct (ELF reconstruction); hooking is via ftrace/tracepoint, not the syscall table (`check_syscall` clean), netfilter, or afinfo.
- Loader PID 2669 had exited at dump time (not in `pslist`); recorded only in `kmsg` as `Task(2669)`.

# HTB Sherlock :  Phantom :  PoC / Solver

Reproduce every answer from the memory dump with Volatility 3.

## Setup
```
export PATH="$HOME/.local/bin:$PATH"
cd /home/scop/htb-phantom/extract/phantom
SYM=/home/scop/htb-phantom/symbols
vol -q -f dump_srv.mem -s $SYM linux.hidden_modules        > hidden_modules.out
vol -q -f dump_srv.mem -s $SYM linux.kmsg                   > kmsg.out
vol -q -f dump_srv.mem -s $SYM linux.tracing.tracepoints.CheckTracepoints > tracepoints.out
vol -q -f dump_srv.mem -s $SYM linux.tracing.ftrace.CheckFtrace            > ftrace.out
vol -q -f dump_srv.mem -s $SYM linux.sockscan               > sockscan.out
vol -q -f dump_srv.mem -s $SYM linux.lsof                   > lsof.out
vol -q -f dump_srv.mem -s $SYM linux.envars                 > envars.out
vol -q -f dump_srv.mem -s $SYM linux.check_syscall          > check_syscall.out   # clean (no syscall-table hooks)
```

## Re-deriving the answers (one-liners)

T1/T2 :  hidden module + taints:
```
awk -F'\t' '/singularity/{print $2, $4}' hidden_modules.out
# singularity  OOT_MODULE,UNSIGNED_MODULE
```

T3/T4 :  load time + loading PID (kmsg):
```
grep -i singularity kmsg.out | head -1
# kern  warn  2490.473832  Task(2669)  singularity: loading out-of-tree module taints kernel.
```

T5 :  hooked tracepoint:
```
awk -F'\t' '/singularity/{print $1}' tracepoints.out
# sched_process_fork
```

T6/T7 :  C2 IP:port (sockscan):
```
grep -E "192.168.200.164" sockscan.out | head
# -> destination 192.168.200.164 port 8081
```

T8 :  compromised bash PIDs (lsof):
```
awk -F'\t' '$3=="bash" && $5 ~ /^socket:/{print $1}' lsof.out | sort -un | tr '\n' ','
# 2693,2695,2698
```

T9 :  hook count (ftrace):
```
grep -c "singularity" ftrace.out
# 82
```

T10 :  hide IPv4 connections:
```
grep -i "tcp4_seq_show" ftrace.out | awk -F'\t' '{print $4}'
# tcp4_seq_show
```

T11 :  getdents variants:
```
grep -ic "getdents" ftrace.out
# 5
```

T12 :  ICMP covert channel:
```
grep -i "icmp_rcv" ftrace.out | awk -F'\t' '{print $4}'
# icmp_rcv
```

T13 :  centralized callback address:
```
awk -F'\t' '/singularity/{print $3}' ftrace.out | sort -u
# 0xffffc0b3aac0
```

T14 :  priv-escalation env var value:
```
grep -i "OPERATOR" envars.out | awk -F'\t' '{print $5}'
# access
```

## Final answers
| # | Answer |
|---|--------|
| 1 | singularity |
| 2 | OOT_MODULE, UNSIGNED_MODULE |
| 3 | 2490.473832 |
| 4 | 2669 |
| 5 | sched_process_fork |
| 6 | 192.168.200.164 |
| 7 | 8081 |
| 8 | 2693,2695,2698 |
| 9 | 82 |
| 10 | tcp4_seq_show |
| 11 | 5 |
| 12 | icmp_rcv |
| 13 | 0xffffc0b3aac0 |
| 14 | access |

## Evidence files
`hidden_modules.out`, `kmsg.out`, `tracepoints.out`, `ftrace.out`, `sockscan.out`, `lsof.out`, `envars.out`, `check_syscall.out` :  all under `/home/scop/htb-phantom/extract/phantom/`.

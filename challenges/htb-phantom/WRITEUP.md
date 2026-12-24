# HTB Sherlock :  Phantom :  Writeup

## Environment
- Dump: `dump_srv.mem` (~6.9 GB), symbols: `Ubuntu_6.8.0-87-generic.json`
- Volatility 3 Framework 2.28.2
- Command pattern: `vol -q -f dump_srv.mem -s <symbols dir> <plugin>`

## Task-by-task derivation

### T1 :  Hidden kernel module name
`linux.hidden_modules` lists module structs present in memory but unlinked from `lsmod`:
```
0xffffc0b42640  singularity  0x19000  OOT_MODULE,UNSIGNED_MODULE  N/A
```
Answer: **singularity**

### T2 :  Kernel taint flags
Same hidden_modules row, Taints column:
```
OOT_MODULE,UNSIGNED_MODULE
```
Alphabetical (O < U). Answer: **OOT_MODULE, UNSIGNED_MODULE**

### T3 :  Module load time (seconds since boot)
`linux.kmsg` (kernel ring buffer) timestamps are seconds-since-boot:
```
kern  warn  2490.473832  Task(2669)  singularity: loading out-of-tree module taints kernel.
kern  notice 2490.473840 Task(2669)  singularity: module verification failed: signature and/or required key missing
```
Answer: **2490.473832**

### T4 :  PID of process that loaded the module
The kmsg line attributes the load to `Task(2669)`. PID 2669 had exited by dump time (absent from `pslist`), so it only appears in kmsg.
Answer: **2669**

### T5 :  Hooked kernel tracepoint
`linux.tracing.tracepoints.CheckTracepoints`:
```
sched_process_fork  0xffff961fbae0  -  0xffffc0b3a990  10  singularity  0xffffc0b42640
```
Answer: **sched_process_fork**

### T6 :  C2 server IP / T7 :  C2 port
`linux.sockscan` shows three established sockets:
```
192.168.200.177:48440 -> 192.168.200.164:8081  ESTABLISHED
192.168.200.177:48444 -> 192.168.200.164:8081  ESTABLISHED
192.168.200.177:48454 -> 192.168.200.164:8081  ESTABLISHED
```
Answer T6: **192.168.200.164**
Answer T7: **8081**

### T8 :  Compromised bash PIDs connected to C2
`linux.lsof` maps PIDs to socket fds. Exactly three root `bash` processes have only socket fds (reverse shells):
```
2693 bash 0 socket:[17361] ...  2695 bash 0 socket:[17366] ...  2698 bash 0 socket:[17371] ...
```
Other bash PIDs (2774, 2792, 2861) use `/dev/pts/*` (legit shells).
Answer: **2693,2695,2698**

### T9 :  Number of hooks installed
`linux.tracing.ftrace.CheckFtrace`: 82 ftrace hook rows, all module `singularity`, all dispatching to callback `0xffffc0b3aac0`. `check_syscall`, `check_afinfo`, and netfilter were clean (hooking is ftrace/tracepoint-based, not syscall-table).
Answer: **82**

### T10 :  Function hooked to hide IPv4 connections
ftrace hook:
```
0xffffc0b3e3e0  -  0xffffc0b3aac0  tcp4_seq_show  singularity  0xffffc0b35000
```
`tcp4_seq_show` renders `/proc/net/tcp`; hooking it hides IPv4 connections.
Answer: **tcp4_seq_show**

### T11 :  getdents variants hooked
ftrace getdents hooks (5):
```
__ia32_compat_sys_getdents, __ia32_sys_getdents, __ia32_sys_getdents64,
__x64_sys_getdents, __x64_sys_getdents64
```
Answer: **5**

### T12 :  Function hooked for ICMP covert channel
ftrace hook:
```
0xffffc0b422c0  -  0xffffc0b3aac0  icmp_rcv  singularity  0xffffc0b35000
```
Answer: **icmp_rcv**

### T13 :  Centralized callback function address
All ftrace hooks + tracepoint dispatch to a single callback:
Answer: **0xffffc0b3aac0**

### T14 :  Suspicious privilege-escalation env var value
`linux.envars` on `bash` 2792:
```
2792  2774  bash  OPERATOR  access
```
`OPERATOR=access` is an atypical trigger-style var consistent with a setuid escalation backdoor.
Answer: **access**

## Verification notes
- `linux.module_extract --base 0xffffc0b42640` failed (hidden module struct cannot reconstruct ELF); hooking confirmed via ftrace/tracepoint plugins instead.
- `check_syscall` returned no hooked syscall-table entries :  rootkit hooks via ftrace, not the syscall table.

# HTB Cyberpsychosis :  Executive Report

## Engagement summary
- **Challenge:** Cyberpsychosis (Easy, 4.9★, 260 XP)
- **Target:** `154.57.164.73:34653` (QEMU SeaBIOS/iPXE serial console)
- **Result:** SOLVED :  flag retrieved
- **Flag:** `HTB{N0w_Y0u_C4n_S33_m3_4nd_th3_r00tk1t_h4s_b33n_sUcc3ssfully_d3f34t3d!!}`

## Findings
Attackers implanted the `diamorphine` LKM rootkit (m0nad) on the target host.
The rootkit hooks the `getdents`/`getdents64` syscalls to hide any filesystem
entry whose name begins with the magic string `psychosis`, and hides itself from
`/proc/modules` via `module_hide`. As a result, the directory `/opt/psychosis/`
(containing the rootkit binary `diamorphine.ko` and `flag.txt`) was invisible to
normal directory listing while the hook was active.

## Business impact
A kernel-level rootkit grants attackers persistent, stealthy access and the
ability to conceal files, processes, and its own presence from administrators and
standard monitoring tools. The hidden `flag.txt` represents exfiltratable or
otherwise sensitive data that was being concealed.

## Remediation
- Identify and remove the `diamorphine` kernel module (unhook `getdents`/`kill`,
  restore the original syscall table).
- Delete `/opt/psychosis/` and any `psychosis`-prefixed artifacts.
- Audit the host for additional rootkits or persistence mechanisms.
- Restrict kernel-module loading (`CAP_SYS_MODULE`) and harden the serial
  console / out-of-band management access.

## Evidence
- Rootkit magic string `psychosis` (`0x69736f6863797370`) confirmed in `diamorphine.ko`
- Hidden directory `/opt/psychosis/` discovered on target (visible only when
  `getdents` hook is inactive)
- Flag retrieved via `cat /opt/psychosis/flag.txt`

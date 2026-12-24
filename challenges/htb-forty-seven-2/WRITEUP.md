# FortySeven-2 :  WRITEUP.md
# HTB Sherlock :  FortySeven-2 :  Technical Deep-Dive

## Challenge overview
FortySeven-2 is a threat-intelligence / malware-analysis Sherlock. Players are given three public threat-intelligence reports (Kaspersky SecureList; Knownsec 404 Team APT-K-47 "Mysterious Elephant"; Knownsec 404 Asyncshell analysis) and asked to profile an APT group using Hajj-themed phishing lures against government and diplomatic officials to steal WhatsApp data.

## Attack chain (reconstructed from public reporting)
1. **Initial access** :  Hajj-themed phishing lures delivered to government/diplomatic targets.
2. **Early chain** :  Vtyrei downloader fetches subsequent payloads.
3. **Execution / backdoor** :  ORPCBackdoor communicates via Office Remote Procedure Call; first malicious exported entry function `GetFileVersionInfoByHandleEx(void)`.
4. **Shell access** :  Asyncshell shell backdoor (v1–v4); C2 evolved from TCP to HTTPS (Asyncshell-v2, active from 2024).
5. **Persistence** :  Registry Run Keys / Startup Folder (MITRE ATT&CK T1547.001).
6. **Execution environment** :  MemLoader HidenDesk reflective PE loader creates hidden desktop `MalwareTech_Hidden`; sandbox evasion via active-process count (< 40 → exit).
7. **Exfiltration** :  Stom Exfiltrator (Desktop/Downloads + all drives except C:), Uplo Exfiltrator, ChromeStealer Exfiltration (WhatsApp/Chrome data), BabShell reverse shell.

## Public evidence mapping
| Question area | Answer (per public writeups) | Source |
|---------------|------------------------------|--------|
| Threat actor | Mysterious Elephant / APT-K-47 | Knownsec 404 |
| Activity start | 2022 | Knownsec 404 Asyncshell analysis |
| ORPCBackdoor entry function | `GetFileVersionInfoByHandleEx(void)` | Knownsec 404 Evidence-2 |
| HTTPS C2 backdoor | Asyncshell-v2 | Knownsec 404 Evidence-3 |
| Persistence technique | T1547.001 Registry Run Keys | Public writeups |
| Hidden desktop | `MalwareTech_Hidden` | Public writeups |

## Limitation
No local solution artifacts, flag, or task answers exist on disk for FortySeven-2. This WRITEUP is a research reconstruction from public sources (cyphera.my.id "HTB Sherlock Write-Up FortySeven-1", dudji.com FortySeven-1 writeup, naval0505 GitHub repo). Verify each answer against the live HTB Sherlock evidence before submission.

## References
- https://blog.cyphera.my.id/htb-sherlock-write-up-fortyseven-1
- https://dudji.com/writeups/sherlocks/threat-intelligence/fortyseven-1/
- https://github.com/naval0505/HackTheBox---Sherlocks

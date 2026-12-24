# FortySeven-2 :  POC.md
# HTB Sherlock :  FortySeven-2 :  Proof of Concept / Solver Notes

## Status
No local solver script or flag artifact exists for FortySeven-2 on disk. This POC documents the research-based approach for re-deriving answers from the HTB Sherlock evidence archive.

## Re-derivation approach
1. Download the FortySeven-2 Sherlock evidence ZIP from HTB (password: `hackthebox` unless HTB states otherwise).
2. Read the three evidence reports: Kaspersky SecureList, Knownsec 404 APT-K-47 "Mysterious Elephant", Knownsec 404 Asyncshell analysis.
3. Cross-reference each Sherlock question against the report sections:
   - Threat-actor identity → Knownsec 404 APT-K-47 profile
   - ORPCBackdoor entry function → Knownsec 404 Evidence-2 exported-functions section (`GetFileVersionInfoByHandleEx(void)`)
   - HTTPS C2 backdoor name → Knownsec 404 Evidence-3 (`Asyncshell-v2`)
   - Persistence → Registry Run Keys / Startup Folder (MITRE ATT&CK T1547.001)
   - Hidden desktop → `MalwareTech_Hidden` (MemLoader HidenDesk)
4. Submit each answer in the HTB Sherlock UI.

## Public references
- https://blog.cyphera.my.id/htb-sherlock-write-up-fortyseven-1
- https://dudji.com/writeups/sherlocks/threat-intelligence/fortyseven-1/
- https://github.com/naval0505/HackTheBox---Sherlocks

## Limitation
This is a research reconstruction, not an executed solver. No flag or task answers are stored locally.

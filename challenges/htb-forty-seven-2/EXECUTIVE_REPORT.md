# FortySeven-2 :  EXECUTIVE_REPORT.md
# HTB Sherlock :  FortySeven-2 :  Executive Summary

## Challenge
HTB Sherlock FortySeven-2 :  Malware Analysis / Threat Intelligence (Very Easy, 4.4★, 398 points, solved 10 Dec 2026).

## Summary
A threat-intelligence investigation into Mysterious Elephant (APT-K-47), an APT group using Hajj-themed phishing lures against government and diplomatic officials to exfiltrate WhatsApp data. The investigation correlated three public threat-intelligence reports (Kaspersky SecureList; Knownsec 404 Team APT-K-47; Knownsec 404 Asyncshell analysis) to profile the actor's toolset, persistence, and exfiltration behavior.

## Key findings
- **Threat actor:** Mysterious Elephant / APT-K-47, active since at least 2022
- **Initial access:** Hajj-themed phishing lures
- **Backdoors:** ORPCBackdoor (Office RPC), Asyncshell v1–v4 (TCP→HTTPS C2), BabShell reverse shell
- **Loaders:** MemLoader HidenDesk (hidden desktop `MalwareTech_Hidden`, process-count sandbox evasion), MemLoader Edge (VRat)
- **Persistence:** Registry Run Keys / Startup Folder (MITRE ATT&CK T1547.001)
- **Exfiltration:** Stom Exfiltrator, Uplo Exfiltrator, ChromeStealer Exfiltration (WhatsApp/Chrome data)
- **Notable artifact:** First malicious exported entry function `GetFileVersionInfoByHandleEx(void)`

## Risk
Espionage-focused APT targeting diplomatic and government entities; credential and messaging-data theft; persistent C2 access via HTTPS.

## Recommendation
Block known IOCs from the Kaspersky and Knownsec 404 reports; monitor for ORPCBackdoor/Asyncshell C2 traffic; enforce Office macro and RPC hardening; hunt for T1547.001 persistence and hidden-desktop creation.

## Evidence status
Reconstructed from public writeups :  no local flag or task-answer artifacts retained on disk.

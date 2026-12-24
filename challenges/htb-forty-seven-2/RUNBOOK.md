# FortySeven-2 :  RUNBOOK.md
# HTB Sherlock :  FortySeven-2 (Malware Analysis / Threat Intelligence)

## Source
Research note reconstructed from public threat-intelligence reporting (no local solution artifacts on disk :  HTB lab instance not retained).
Category: Malware Analysis / Threat Intelligence · Difficulty: Very Easy · Rating 4.4★ (21 votes) · 398 points · 10 Dec 2026

## Scenario
An APT group is using Hajj-themed phishing lures to target government and diplomatic officials, with the goal of stealing WhatsApp-related data. Fragmented intelligence from public cybersecurity vendor reports, blog posts, and internal security alerts must be correlated to build a comprehensive threat-actor profile: identity, tools, motives, persistence, and exfiltration behavior.

## Evidence sources (public)
- Kaspersky SecureList report :  latest campaign documentation (early 2025), BabShell, MemLoader, WhatsApp exfiltration tools
- Knownsec 404 Team :  APT-K-47 "Mysterious Elephant" analysis (Evidence-2)
- Knownsec 404 Team :  Asyncshell analysis (Evidence-3)

## Key toolset (correlated across reports)
| Tool | Type | Source |
|------|------|--------|
| ORPCBackdoor | Backdoor (Office RPC-based) | Evidence-2 |
| Asyncshell (v1–v4) | Shell backdoor | Evidence-3 |
| BabShell | Reverse shell | Evidence-1 |
| MemLoader HidenDesk | Reflective PE loader (hidden desktop "MalwareTech_Hidden") | Evidence-1 |
| MemLoader Edge | Loader (VRat) | Evidence-1 |
| Uplo Exfiltrator | Data exfiltration | Evidence-1 |
| Stom Exfiltrator | Data exfiltration (Desktop/Downloads + all drives except C:) | Evidence-1 |
| ChromeStealer Exfiltration | Chrome/WhatsApp credential & data theft | Evidence-1 |
| Vtyrei | Early-chain downloader | Evidence-1 |

## Notable findings
- First malicious exported entry function of ORPCBackdoor (per Knownsec 404 Evidence-2): `GetFileVersionInfoByHandleEx(void)`
- Asyncshell evolved C2 from TCP to HTTPS; updated version labeled `Asyncshell-v2`, in use from 2024
- MemLoader HidenDesk sandbox evasion: terminates if fewer than 40 active processes
- MITRE ATT&CK persistence: Registry Run Keys / Startup Folder :  T1547.001
- Hidden desktop created: `MalwareTech_Hidden`
- Group activity dates back to at least 2022

## Verification
No local flag or task answers available :  this RUNBOOK is a research reconstruction from public writeups (cyphera.my.id, dudji.com, naval0505 GitHub). Re-derive answers against the actual HTB Sherlock evidence archive when re-attempting.

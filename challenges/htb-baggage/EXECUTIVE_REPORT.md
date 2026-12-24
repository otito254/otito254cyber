# Baggage :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: Baggage
- **Difficulty:** Very Easy (4.1★, 292 XP)
- **Category:** DFIR :  Windows Shellbag Forensics
- **Status:** SOLVED :  all 10 tasks answered

### Executive Summary
The Baggage Sherlock is a Windows registry-forensics exercise. A compromised employee workstation (`PROD-WORKSTATION`, user `steve`) was used by an attacker to search for sensitive data, browse local work folders, access a production network share, stage collected files, and prepare them for exfiltration. The evidence is a KAPE collection of registry hives (`NTUSER.DAT`, `UsrClass.dat`, `DEFAULT`) captured on 2025-09-03.

Windows Shellbags :  artifacts created when a user browses folders in Explorer :  recorded the attacker's full activity: archive download, search-tool deployment, sensitive-folder access, network-share pillaging, data staging, and archive compression. All ten investigative questions are answerable from the Shellbag timestamps and paths in `steve\UsrClass.dat`.

### Key Findings

| # | Question | Answer | Significance |
|---|----------|--------|--------------|
| 1 | Downloaded archive | `1.zip` | Initial foothold / tool delivery |
| 2 | Search utility | `Everything 1.4.1.1028` | Attacker brought their own enumeration tool |
| 3 | VPN folder accessed | `2025-09-03 07:31:05` | Sensitive VPN configuration targeted |
| 4 | Password directory | `OnePassword MasterPass` | Credential store accessed |
| 5 | Network share | `\\Prod-ns-2\prodshare` | Lateral data access via UNC |
| 6 | Dam construction planned | `2027` | Sensitive infrastructure project identified |
| 7 | Network archive | `Dam Construction Engineer Plans.zip` | Exfiltration target on the share |
| 8 | Archive accessed | `2025-09-03 07:34:04` | Confirmed access to network data |
| 9 | Staging folder | `C:\Users\steve\Pictures\a` | Data staged before exfiltration (T1074.001) |
| 10 | Exfiltration archive accessed | `2025-09-03 07:34:30` | `C:\Users\steve\Pictures\a.zip` compressed and ready |

### Attack Narrative
1. **Download & tooling:** The attacker opened `1.zip` and deployed the Everything search utility (v1.4.1.1028) to rapidly enumerate the filesystem for sensitive data.
2. **Local discovery:** Browsed `Documents` subfolders including `OT Station 3 internal VPN` (07:31:05), `Engineers Tab`, and `OnePassword MasterPass` :  locating VPN configs, credentials, and engineering data.
3. **Network access:** Connected to `\\Prod-ns-2\prodshare`, browsed `Construction 2027`, and accessed `Dam Construction Engineer Plans.zip` (07:34:04).
4. **Staging:** Collected copies of the sensitive folders into `C:\Users\steve\Pictures\a` (07:33:16), using the Pictures folder to blend with legitimate user content.
5. **Exfiltration prep:** Compressed the staging folder into `C:\Users\steve\Pictures\a.zip`, which was accessed at 07:34:30 :  the archive was ready for exfiltration when KAPE captured the hives at 07:53.

### Impact
- Sensitive local data (VPN configs, password manager, engineering documents) accessed and staged.
- Network-share data (`\\Prod-ns-2\prodshare\Construction 2027\Dam Construction Engineer Plans.zip`) accessed and staged.
- An exfiltration-ready archive (`Pictures\a.zip`) was created; exfiltration itself was not observed within the evidence window.

### Remediation Recommendations
- Enable and retain Shellbag/UsrClass logging; forward to SIEM for folder-access monitoring.
- Alert on archive creation in user profile folders (e.g., `Pictures\*.zip`) followed by rapid access.
- Monitor UNC access to production shares (`\\Prod-ns-2\prodshare`) from endpoint workstations.
- Restrict deployment of third-party enumeration tools (Everything) via application control.
- Investigate whether `a.zip` left the host (check proxy/firewall logs after 07:34:30).

### Files
- Evidence: `/home/scop/Downloads/Baggage.zip` (pw: `hacktheblue`)
- Parsed output: `reports/steve_usrclass.txt` (Shellbags), `ConsoleLog.txt`, `CopyLog.csv`
- `RUNBOOK.md` :  operational guide; `WRITEUP.md` :  technical deep-dive; `POC.md` :  proof of concept

# Baggage :  WRITEUP.md
## Technical Deep-Dive

### Challenge Details
- **Name:** Baggage
- **Difficulty:** Very Easy (4.1★)
- **XP:** 292
- **Category:** DFIR :  Windows Shellbag Forensics
- **Evidence:** `Baggage.zip` (password: `hacktheblue`), a KAPE collection of registry hives from `PROD-WORKSTATION`

### Artifacts

#### Registry Hives
The KAPE collection (`extracted/Baggage/C/Users/steve/`) contains:
- `NTUSER.DAT` :  user configuration hive (locked at collection, deferred copy)
- `AppData\Local\Microsoft\Windows\UsrClass.dat` :  Shellbag source (Win7+ `BagMRU` under `Local Settings\Software\Microsoft\Windows\Shell`)
- `ntuser.dat.LOG1/2` :  transaction logs

`ConsoleLog.txt` confirms machine `PROD-WORKSTATION`, user `steve`, KAPE run 2025-09-03 07:53:05 via target `RegistryHivesUser`.

#### Shellbag Format
Shellbags record folders opened in Windows Explorer. The `RegRipper` `shellbags` plugin parses `BagMRU`/`BagMRU` keys and emits one row per shell item:

```
MRU Time | Modified | Accessed | Created | Zip_Subfolder | MFT File Ref | Resource
```

The `MRU Time` (registry last-write) is the interaction timestamp. `Resource` shows the shell namespace path, e.g. `My Computer\CLSID_Downloads\1.zip`, `My Network Places\Prod-ns-2\\\\Prod-ns-2\prodshare`, or nested ZIP contents like `...\Temp1_a.zip\a\Dam Construction Engineer Plans.zip`.

### Methodology

The `shellbags` RegRipper plugin was run against `steve\UsrClass.dat` (the primary Shellbag hive for Win7+):

```bash
perl /usr/lib/regripper/rip.pl -r UsrClass.dat -p shellbags
```

Note: use `-p` for a single plugin; `-f` expects a profile and fails with `Can't locate .../.pl`. `NTUSER.DAT` returns "Shell/BagMRU not found" :  Shellbags for Win7+ live in `UsrClass.dat`, so `NTUSER.DAT` yields no Shellbag rows.

### Task-by-Task Analysis

#### Task 1 :  Downloaded archive: `1.zip`
Shellbag entry `My Computer\CLSID_Downloads\1.zip [1870028]`, MRU 2025-09-03 07:26:18. The attacker opened `1.zip` from Downloads :  the initial archive containing tooling.

#### Task 2 :  Search utility: `Everything 1.4.1.1028`
Entry `...\AppData\Local\Temp\Temp1_1.zip\1\Everything-1.4.1.1028.x64.zip [1869716]`, MRU 2025-09-03 07:26:24. The Everything search utility was extracted to Temp immediately after `1.zip`, used for rapid filesystem enumeration.

#### Task 3 :  VPN folder accessed: `2025-09-03 07:31:05`
Entry `...\OT Station 3 internal VPN [Desktop\1\1\2\]`, MRU 2025-09-03 07:31:05 (Modified/Accessed 07:11:50). The attacker browsed the victim's VPN configuration folder.

#### Task 4 :  Password directory: `OnePassword MasterPass`
Entry `...\OnePassword MasterPass [Desktop\1\1\0\]`, Modified/Accessed/Created 2025-09-03 07:12:18. Directory containing the victim's stored passwords.

#### Task 5 :  Network share UNC: `\\Prod-ns-2\prodshare`
Entries `My Network Places\Prod-ns-2` (07:32:23) and `My Network Places\Prod-ns-2\\\\Prod-ns-2\prodshare` (07:32:23). Shellbags record UNC paths when network shares are browsed in Explorer.

#### Task 6 :  Dam construction year: `2027`
Entry `...\prodshare\Construction 2027 [Desktop\3\0\0\0\]`, MRU 2025-09-03 07:34:04 (Created 07:00:26, Modified 07:00:54, Accessed 07:21:46). The `Construction 2027` folder on the share relates to dam construction planned for 2027.

#### Task 7 :  Network archive: `Dam Construction Engineer Plans.zip`
Found inside the Temp extraction of `a.zip`: `...\Temp1_a.zip\a\Dam Construction Engineer Plans.zip [1955172]`, Created 2024-02-16 12:35:02. This is the archive that existed on the network share and was staged.

#### Task 8 :  Network archive accessed: `2025-09-03 07:34:04`
The parent `Construction 2027` node MRU is 07:34:04, confirming the attacker accessed the network archive at that time.

#### Task 9 :  Staging folder: `C:\Users\steve\Pictures\a`
Entry `My Computer\Pictures\a [Desktop\1\2\0\]`, Modified/Accessed/Created 2025-09-03 07:33:16. The attacker created folder `a` inside steve's `Pictures` directory to stage collected sensitive files (OnePassword MasterPass, Engineers Tab, OT Station 3 internal VPN) before compression. Pictures was likely chosen to blend with legitimate user content.

#### Task 10 :  Exfiltration archive accessed: `2025-09-03 07:34:30`
Entry `My Computer\Pictures\a.zip [Desktop\1\2\1\]`:
- Created: 2025-09-03 07:34:24
- Modified/Accessed: 2025-09-03 07:34:26
- **Registry last-write (interaction): 2025-09-03 07:34:30**

HTB's expected answer is the shellbag interaction time: **07:34:30**. The staging folder was compressed into `a.zip` and the archive was opened/interacted with at 07:34:30, ready for exfiltration.

### Full Timeline (from Shellbags)

| Time | Action |
|------|--------|
| 07:26:18 | Opened `1.zip` (Downloads) |
| 07:26:24 | Extracted `Everything-1.4.1.1028.x64.zip` to Temp |
| 07:31:05 | Browsed `OT Station 3 internal VPN` |
| 07:32:23 | Accessed `\\Prod-ns-2\prodshare` |
| 07:33:16 | Created staging folder `C:\Users\steve\Pictures\a` |
| 07:34:04 | Accessed `Construction 2027` / `Dam Construction Engineer Plans.zip` on share |
| 07:34:24 | Created `C:\Users\steve\Pictures\a.zip` |
| 07:34:26 | `a.zip` modified/accessed |
| 07:34:30 | `a.zip` shellbag written :  exfiltration archive ready |
| 07:34:40 | `Dam Construction Engineer Plans.zip` visible inside `Temp1_a.zip` extraction |
| 07:53:05 | KAPE collected hives |

### MITRE ATT&CK Mapping
| Technique | ID | Evidence |
|-----------|-----|----------|
| File and Directory Discovery | T1083 | Everything utility used to enumerate filesystem |
| Data from Local System | T1005 | Accessed VPN, passwords, engineering docs |
| Data from Network Shared Drive | T1039 | Accessed `\\Prod-ns-2\prodshare` |
| Data Staging | T1074.001 | Staged data in `C:\Users\steve\Pictures\a` |
| Archive Collected Data | T1560.001 | Compressed staging folder to `Pictures\a.zip` |

### Files
- `/home/scop/Downloads/Baggage.zip` :  challenge evidence (pw: `hacktheblue`)
- `reports/steve_usrclass.txt` :  RegRipper Shellbags output (primary evidence)
- `reports/steve_ntuser.txt`, `reports/admin_*` :  secondary hives (no Shellbags)
- `ConsoleLog.txt`, `CopyLog.csv` :  KAPE collection metadata
- `RUNBOOK.md`, `EXECUTIVE_REPORT.md`, `POC.md` :  companion documentation

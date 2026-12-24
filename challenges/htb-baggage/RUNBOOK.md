# Baggage :  RUNBOOK.md
## Operational Guide

### Challenge Overview
- **Challenge:** Baggage (Very Easy, 4.1★, 292 XP)
- **Category:** DFIR :  Windows Shellbag Forensics
- **Status:** SOLVED :  all 10 tasks answered
- **Zip password:** `hacktheblue`
- **Challenge file:** `/home/scop/Downloads/Baggage.zip`

### Evidence Summary
The KAPE collection (`Baggage.zip`) contains registry hives copied from a compromised Windows 10 workstation (`PROD-WORKSTATION`) via KAPE on 2025-09-03 07:53:
- `C:\Users\steve\NTUSER.DAT` :  user registry hive (target account)
- `C:\Users\steve\AppData\Local\Microsoft\Windows\UsrClass.dat` :  Shellbag source (Win7+ BagMRU)
- `C:\Users\admin\NTUSER.DAT` + `UsrClass.dat` :  second profile (not the compromised account)
- `C:\Windows\System32\config\DEFAULT` :  system hive
- `ConsoleLog.txt` / `CopyLog.csv` :  KAPE collection metadata

Shellbags live in `UsrClass.dat` under `Local Settings\Software\Microsoft\Windows\Shell\BagMRU` and record every folder the user opened in Windows Explorer, including ZIP container contents and UNC network paths.

### Tooling
- `RegRipper` (`/usr/lib/regripper/rip.pl`) with the `shellbags` plugin :  parses BagMRU from UsrClass.dat/NTUSER.DAT
- `strings` :  fallback for raw path recovery from hives
- No network/Python deps required (pip unavailable offline)

### Step-by-Step Execution

1. **Extract the evidence zip**
   ```bash
   mkdir -p /home/scop/.hermes/cache/scratch/htb-baggage
   cd /home/scop/.hermes/cache/scratch/htb-baggage
   unzip -o -P hacktheblue /home/scop/Downloads/Baggage.zip -d extracted
   ```

2. **Parse Shellbags from the compromised user's hives**
   ```bash
   B=extracted/Baggage/C/Users/steve
   perl /usr/lib/regripper/rip.pl -r $B/NTUSER.DAT -p shellbags > reports/steve_ntuser.txt
   perl /usr/lib/regripper/rip.pl -r $B/AppData/Local/Microsoft/Windows/UsrClass.dat -p shellbags > reports/steve_usrclass.txt
   ```
   Use `-p` (not `-f`); `-f` expects a profile name and will fail with `Can't locate .../.pl`.

3. **Cross-reference against KAPE logs**
   - `ConsoleLog.txt` confirms machine `PROD-WORKSTATION`, user `steve`, KAPE run at 07:53:05.
   - `CopyLog.csv` confirms hive timestamps and that NTUSER.DAT was locked (deferred copy).

4. **Answer each task from the Shellbag output**

| # | Question | Answer | Evidence (steve UsrClass.dat) |
|---|----------|--------|-------------------------------|
| 1 | Downloaded archive name | `1.zip` | `My Computer\CLSID_Downloads\1.zip` :  MRU 07:26:18 |
| 2 | Search utility | `Everything 1.4.1.1028` | `...\Temp\Temp1_1.zip\1\Everything-1.4.1.1028.x64.zip` :  07:26:24 |
| 3 | VPN folder accessed | `2025-09-03 07:31:05` | `...\OT Station 3 internal VPN` :  MRU 07:31:05 |
| 4 | Password directory | `OnePassword MasterPass` | `...\OnePassword MasterPass` :  07:12:18 |
| 5 | Network share UNC | `\\Prod-ns-2\prodshare` | `My Network Places\Prod-ns-2\\\\Prod-ns-2\prodshare` :  07:32:23 |
| 6 | Dam construction year | `2027` | `...\prodshare\Construction 2027` :  07:34:04 |
| 7 | Network archive name | `Dam Construction Engineer Plans.zip` | inside `Temp1_a.zip\a\` :  07:34:40 |
| 8 | Network archive accessed | `2025-09-03 07:34:04` | `...\Construction 2027` node MRU 07:34:04 |
| 9 | Staging folder full path | `C:\Users\steve\Pictures\a` | `My Computer\Pictures\a` :  created/accessed 07:33:16 |
| 10 | Exfiltration archive accessed | `2025-09-03 07:34:30` | `My Computer\Pictures\a.zip` :  registry last write 07:34:30 |

5. **Submit via the HTB Sherlock page** :  Tasks 1–8 were already submitted; submit Task 9 (`C:\Users\steve\Pictures\a`) and Task 10 (`2025-09-03 07:34:30`).

### Attack Timeline (reconstructed from Shellbags)
| Time | Action |
|------|--------|
| 07:26:18 | Opened `1.zip` from Downloads |
| 07:26:24 | Extracted `Everything-1.4.1.1028.x64.zip` search utility to Temp |
| 07:31:05 | Browsed `OT Station 3 internal VPN` (sensitive folder) |
| 07:32:23 | Accessed network share `\\Prod-ns-2\prodshare` |
| 07:34:04 | Browsed `Construction 2027` on the share (dam plans) |
| 07:33:16 | Created staging folder `C:\Users\steve\Pictures\a` |
| 07:34:30 | Compressed staging data into `C:\Users\steve\Pictures\a.zip` (archive accessed) |
| 07:34:40 | `Dam Construction Engineer Plans.zip` present inside Temp extraction of `a.zip` |
| 07:53:05 | KAPE collected registry hives (evidence captured) |

### Notes
- The `shellbags` plugin reports the **registry last-write time** as the MRU/interaction time :  use that column, not the file Modified/Accessed/Created columns inside the entry.
- Task 9's folder (`Pictures\a`) was chosen to blend with legitimate user content; it contained copies of OnePassword MasterPass, Engineers Tab, and OT Station 3 internal VPN.
- Task 10's `a.zip` was created at 07:34:24 but the **accessed** answer HTB expects is the shellbag last-write: `07:34:30`.

### Files
- `/home/scop/Downloads/Baggage.zip` :  challenge evidence (pw: `hacktheblue`)
- `extracted/` :  unpacked KAPE collection
- `reports/*.txt` :  RegRipper shellbags output per hive
- `RUNBOOK.md`, `WRITEUP.md`, `EXECUTIVE_REPORT.md`, `POC.md` :  this documentation set

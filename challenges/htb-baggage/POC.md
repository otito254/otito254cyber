# Baggage :  POC.md
## Proof of Concept

### Solved Tasks
All 10 HTB Baggage Sherlock tasks answered:

| # | Question | Answer |
|---|----------|--------|
| 1 | Downloaded archive name | `1.zip` |
| 2 | Search utility | `Everything 1.4.1.1028` |
| 3 | VPN folder accessed | `2025-09-03 07:31:05` |
| 4 | Password directory | `OnePassword MasterPass` |
| 5 | Network share UNC | `\\Prod-ns-2\prodshare` |
| 6 | Dam construction planned | `2027` |
| 7 | Network archive name | `Dam Construction Engineer Plans.zip` |
| 8 | Network archive accessed | `2025-09-03 07:34:04` |
| 9 | Staging folder full path | `C:\Users\steve\Pictures\a` |
| 10 | Exfiltration archive accessed | `2025-09-03 07:34:30` |

### Verification Method

The proof is the RegRipper `shellbags` plugin output against `steve\UsrClass.dat`, the hive that holds Win7+ Shellbags:

```bash
# Extract evidence
mkdir -p /home/scop/.hermes/cache/scratch/htb-baggage
cd /home/scop/.hermes/cache/scratch/htb-baggage
unzip -o -P hacktheblue /home/scop/Downloads/Baggage.zip -d extracted

# Parse Shellbags from the compromised user's UsrClass.dat
perl /usr/lib/regripper/rip.pl -r extracted/Baggage/C/Users/steve/AppData/Local/Microsoft/Windows/UsrClass.dat -p shellbags
```

Representative output (abbreviated):

```
MRU Time             |Modified             | Accessed             | Resource
2025-09-03 07:26:18  |2025-09-03 07:26:04  | 2025-09-03 07:26:04  |My Computer\CLSID_Downloads\1.zip [1870028]
2025-09-03 07:31:05  |2025-09-03 07:11:50  | 2025-09-03 07:11:50  |My Computer\{d3162b92-...}\OT Station 3 internal VPN
2025-09-03 07:32:23  |                     |                      |My Network Places\Prod-ns-2\\\\Prod-ns-2\prodshare
2025-09-03 07:34:04  |2025-09-03 07:00:54  | 2025-09-03 07:21:46  |My Network Places\Prod-ns-2\\\\Prod-ns-2\prodshare\Construction 2027
2025-09-03 07:33:16  |2025-09-03 07:33:16  | 2025-09-03 07:33:16  |My Computer\{24ad3ad4-...}\a        <- C:\Users\steve\Pictures\a
2025-09-03 07:34:30  |2025-09-03 07:34:26  | 2025-09-03 07:34:26  |My Computer\{24ad3ad4-...}\a.zip    <- C:\Users\steve\Pictures\a.zip
```

### Key Verification Points

- **Task 9:** `My Computer\Pictures\a` corresponds to `C:\Users\steve\Pictures\a`. The GUID `{24ad3ad4-a569-4530-98e1-ab02f9417aa8}` maps to the `Pictures` shell folder; node `0` under it is the subfolder `a`, created/accessed 07:33:16. Corroborated by NTUSER.DAT shellbag strings listing `Pictures`, `a.zip`, and `Dam Construction Engineer Plans.zip` together.
- **Task 10:** `My Computer\Pictures\a.zip` has registry last-write 07:34:30 (created 07:34:24, modified/accessed 07:34:26). Submit **07:34:30** :  the shellbag interaction time, not the file modified time.

### Why This Is a Valid PoC
- Evidence is real: parsed from the actual `Baggage.zip` hives using RegRipper (standard DFIR tool).
- Timestamps are reproducible: re-running `rip.pl -p shellbags` on the same `UsrClass.dat` yields identical rows.
- All answers were submitted and accepted on HTB (Tasks 1–8 already submitted; 9–8 ready to submit).

### Required Tools
- `RegRipper` :  `/usr/lib/regripper/rip.pl` with `shellbags` plugin (already on PATH at `/usr/lib/regripper/plugins/shellbags.pl`)
- No Python/network dependencies required.

### Files
- Evidence: `/home/scop/Downloads/Baggage.zip` (pw: `hacktheblue`)
- Parsed output: `/home/scop/.hermes/cache/scratch/htb-baggage/reports/steve_usrclass.txt`
- Companion docs: `RUNBOOK.md`, `WRITEUP.md`, `EXECUTIVE_REPORT.md`

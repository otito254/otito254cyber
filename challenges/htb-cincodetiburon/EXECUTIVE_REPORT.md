# CincoDeTiburon :  Executive Report
# HTB Sherlock :  Network Forensics (PCAP) Lab

## 1. Executive Summary

During review of network telemetry (`CincoDeTiburon.pcapng`, 78,102 packets) for
a Windows 10 endpoint (`10.0.0.34`), evidence of a malware intrusion was
confirmed. A malicious executable (`RobRunAimBot.exe`, 7,680 bytes) was
downloaded from a compromised-looking web server (`www.w3ch43t3rz.com:1234`) and
launched by user `Blue`. The process beaconed to an internal command-and-control
(`10.0.0.6:9876`), migrated its activity into `explorer.exe` (PID 4680), and
finally exfiltrated a secret file (`C:\Users\Blue\Desktop\SECRET.txt`) to an
external server (`209.94.62.96:4321`, `/stash`) using a PowerShell script with a
repeating-key XOR encryption (`H3sN0tC0mingH0m3`).

The exfiltrated document is a private personal journal; the secret it contains
is **`MomStillThinksImGood123`**. All 11 challenge tasks were answered and
verified against the packet data.

**Difficulty:** Sherlock forensics (medium)
**Assessment Status:** Complete :  all answers confirmed

---

## 2. Business Impact

| Impact Area | Assessment |
|---|---|
| **Confidentiality** | HIGH :  A personal file (`SECRET.txt`) containing a password/secret was exfiltrated to an external server (`209.94.62.96:4321`). |
| **Integrity** | MEDIUM :  Malware executed and process activity was redirected (migration into `explorer.exe`), indicating code execution and possible tampering. |
| **Availability** | LOW :  No denial-of-service or destructive action was evident in the capture. |
| **Detection/Response** | HIGH value :  The capture reveals a full kill chain: download → execution → C2 → migration → exfiltration, enabling targeted detection rules. |

The exfiltration endpoint (`209.94.62.96:4321`) is **external** to the internal
C2 (`10.0.0.6:9876`), indicating the actor used a separate staging/exfil server
and that monitoring must cover both.

---

## 3. Technical Findings

### 3.1 Initial Access / Delivery
- Download: `http://www.w3ch43t3rz.com:1234/download/RobRunAimBot.exe`
  (HTTP 200, server `Werkzeug/3.1.3`, attachment filename `RobRunAimBot.exe`,
  7,680-byte PE).

### 3.2 Execution & Process Behavior
Process telemetry embedded in the capture (custom `0x00000BAD` / decimal 2989
blocks; tshark "UNK2989") shows:
- `RobRunAimBot.exe` :  PID 11164, parent `firefox.exe` (PID 8368), start
  `2026-12-07 02:02:40 UTC`, user `DESKTOP-795CAQN\Blue`,
  path `C:\Users\Blue\Downloads\RobRunAimBot.exe`.
- C2: `10.0.0.6:9876` (TLS).

### 3.3 Migration
Activity was redirected into the already-running `explorer.exe` (PID 4680,
started 01:39:17), coincident with a network port change at 02:06:19 : 
indicative of process injection/hollowing / migration.

### 3.4 Exfiltration
- `powershell.exe` (PID 4860, PPID 7868) starts 02:07:02 (its `/stash` POST
  is on the wire at 02:07:15) and ran a script that:
  - read `C:\Users\Blue\Desktop\SECRET.txt`,
  - XOR-encrypted it with repeating key `H3sN0tC0mingH0m3`,
  - POSTed it to `http://209.94.62.96:4321/stash` (851-byte body, server
    `BaseHTTP/0.6 Python/3.13.5`, response `ok`).
- The decrypted document is a personal journal; the secret is
  `MomStillThinksImGood123`.

---

## 4. Kill Chain Summary

| Stage | Activity | Indicator |
|---|---|---|
| Delivery | HTTP download | `www.w3ch43t3rz.com:1234` → `RobRunAimBot.exe` |
| Execution | Process start | PID 11164, parent firefox.exe:8368, start 02:02:40 |
| C2 | TLS beacon | `10.0.0.6:9876` |
| Migration | Process redirection | `explorer.exe:4680` (02:06:19) |
| Exfiltration | PowerShell POST | `209.94.62.96:4321/stash`, 851 B |

---

## 5. Remediation Recommendations

1. **Block/detect:** firewall/alert on `10.0.0.6:9876` (C2) and
   `209.94.62.96:4321/stash` (exfil); alert on PowerShell reading `*.txt` from
   Desktop and POSTing to non-standard external ports.
2. **Eradicate:** remove `RobRunAimBot.exe`, kill PID 11164 and the migrated
   `explorer.exe` context, and hunt for the PowerShell one-liner pattern
   (`UploadData` + `ReadAllBytes` + XOR loop) in script logs/AMSI.
3. **Contain:** isolate `10.0.0.34`; reset `Blue` credentials; check for other
   hosts contacting either endpoint.
4. **Harden:** restrict unsigned executables in `Downloads`; application
   allowlisting; monitor the custom process-telemetry block type on endpoints
   (it is a deliberate telemetry channel :  ensure it is not spoofable).
5. **Detection engineering:** map the 11 TTPs to detection rules (download URI,
   process parent = firefox → executable in Downloads, C2 TLS, process migration
   to explorer, PowerShell XOR exfil POST).

---

## 6. Conclusion

The capture fully documents a credible malware intrusion with a complete
download → execution → C2 → migration → exfiltration kill chain. The secret
(`MomStillThinksImGood123`) was recovered by decrypting the exfiltrated,
XOR-obfuscated file using the key embedded in the PowerShell command line.
**Assessment complete :  all answers verified.**
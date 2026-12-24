# CincoDeTiburon :  POC.md
# Working Exploit / Solver :  PCAP Forensics

**Evidence:** `CincoDeTiburon.pcapng` (78,102 packets)
**Victim:** `10.0.0.34`
**Goal:** reconstruct process facts and recover the exfiltrated secret.

---

## 1. Principle

The capture embeds process telemetry in custom pcapng blocks (`0x00000BAD`, decimal 2989; tshark shows "UNK2989"). The
malware beaconed over TLS (no readable metadata), so process facts (PID, PPID,
start time) must come from those blocks. The exfiltrated file was XOR-obfuscated
with a repeating key that is visible in the `powershell.exe` command line; the
secret is recovered by decrypting the exfil body.

Two independent solvers:
1. **Process-block parser** :  extract PID/PPID/start per process (correct field
   mapping: PID=`f3`, PPID=`opt5`, start=`opt9` as Unix ns).
2. **XOR decryptor** :  decrypt the 851-byte exfil body with key
   `H3sN0tC0mingH0m3` and read the secret.

---

## 2. Prerequisites
- `python3` (stdlib only: `struct`, `datetime`, `re`).
- The pcapng and extracted artifacts (`extracted/RobRunAimBot.exe`,
  `extracted/exfil_body.bin`).
- For re-extraction from scratch: `tshark` (for stream/body extraction).

---

## 3. Solver A :  Process Blocks (`proc_blocks.py`)

Save as `proc_blocks.py`, run against the pcapng:

```python
#!/usr/bin/env python3
"""Parse custom pcapng block type 0x00000BAD (decimal 2989; tshark shows
UNK2989) :  process telemetry.

16-byte header (4 x uint32): [0]=0x7F6E PEN, [1]=3, [2]=unrelated (NOT PPID),
[3]=PID.  Then TLV options from offset 16 (uint16 type, uint16 len, value),
with 4-byte padding after each option:
  opt2 = name, opt3 = image, opt4 = command line,
  opt5 = PPID (uint32), opt7 = user, opt9 = start (uint64 Unix NANOSECONDS)
NOTE: options are 4-byte padded :  skip the padding or short lengths (e.g. powershell
opt2 len=14) will misalign and drop later opts.  opt9 is Unix ns, NOT a FILETIME.
"""
import struct, datetime, sys

PCAPNG = sys.argv[1] if len(sys.argv) > 1 else "CincoDeTiburon.pcapng"

data = open(PCAPNG, "rb").read()
blocks, off = [], 0
while off + 8 <= len(data):
    btype, totlen = struct.unpack_from("<II", data, off)
    if totlen < 4 or off + totlen > len(data):
        break
    blocks.append((off, totlen, btype))
    off += totlen

print(f"{'process':20} {'PID':>7} {'PPID':>7}  start_utc (UTC)")
for (boff, tl, bt) in blocks:
    if bt != 0x00000BAD:
        continue
    body = data[boff + 8: boff + tl - 4]
    _pen, _c, _f2, pid = struct.unpack_from("<IIII", body, 0)  # PID = 4th uint32
    pos, opts = 16, {}
    while pos + 4 <= len(body):
        ot, ol = struct.unpack_from("<HH", body, pos); pos += 4
        if pos + ol > len(body):
            break
        opts.setdefault(ot, []).append(body[pos:pos + ol]); pos += ol
        pos += (4 - ((4 + ol) % 4)) % 4   # pcapng options are 4-byte padded

    def g(t):
        v = opts.get(t, [b""])[0]
        try:
            return v.decode(errors="replace").rstrip("\x00")
        except Exception:
            return ""

    name = g(2)
    ppid = struct.unpack("<I", opts[5][0])[0] if len(opts.get(5, [b""])[0]) == 4 else None
    o9 = opts.get(9, [b""])[0]
    start = None
    if len(o9) == 8:
        ns = int.from_bytes(o9, "little")
        start = datetime.datetime.fromtimestamp(ns / 1e9, tz=datetime.timezone.utc)\
                  .strftime("%Y-%m-%d %H:%M:%S")
    if name:
        print(f"{name:20} {pid:>7} {str(ppid):>7}  {start}")
```

Expected (actual output :  all 15 process blocks):
```
process                  PID    PPID  start_utc (UTC)
msedgewebview2.exe      4152    5816  2026-12-07 01:39:20
firefox.exe             8368    8348  2026-12-07 01:39:34
msedge.exe              8976    8536  2026-12-07 01:39:35
copilotapp.exe         10280    9816  2026-12-07 01:39:37
msedge.exe              8536    4680  2026-12-07 01:39:35
copilotapp.exe          9816    4680  2026-12-07 01:39:37
svchost.exe             2292     672  None
svchost.exe             2024     672  None
smartscreen.exe        12236     816  2026-12-07 02:02:37
RobRunAimBot.exe       11164    8368  2026-12-07 02:02:40
mDNSResponder.exe       2180     672  None
svchost.exe             3192     672  None
SearchApp.exe           6804     816  2026-12-07 01:39:21
explorer.exe            4680    4612  2026-12-07 01:39:17
powershell.exe          4860    7868  2026-12-07 02:07:02
```
> Key facts: RobRunAimBot PID 11164, PPID 8368 (= firefox.exe), start
> 2026-12-07 02:02:40. Explorer PID 4680 (migration target). PowerShell PID
> 4860 (PPID 7868) start 02:07:02; its `/stash` POST is on the wire at 02:07:15.
> Note: TLVs are 4-byte padded :  a naive parser that skips padding silently drops
> powershell's `opt4`/`opt5`/`opt9` (this was the trap).

---

## 4. Solver B :  Exfil Decryption (`xor_decrypt.py`)

Save as `xor_decrypt.py` and point it at `extracted/exfil_body.bin`:

```python
#!/usr/bin/env python3
"""Decrypt the repeating-key XOR exfil body and print the secret."""
import sys, re

path = sys.argv[1] if len(sys.argv) > 1 else "extracted/exfil_body.bin"
key = b"H3sN0tC0mingH0m3"          # from the powershell command line
data = open(path, "rb").read()

pt = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
text = pt.decode(errors="replace")
print(text)

m = re.search(r"installer password is '([^']+)'", text)
if m:
    print("\n[+] SECRET =", m.group(1))
```

Expected output tail:
```
... the installer password is 'MomStillThinksImGood123'  better write it down ...
[+] SECRET = MomStillThinksImGood123
```

---

## 5. Extraction from the Raw PCAP (if artifacts missing)

Reassemble the relevant TCP streams and pull the HTTP bodies (scapy or tshark):

```bash
# Download response (RobRunAimBot.exe) :  the 200 body of the /download stream
tshark -r CincoDeTiburon.pcapng -q -z follow,tcp,ascii,<streamnum>

# Exfil POST body (851 bytes) :  stream 165 (50526 -> 209.94.62.96:4321)
tshark -r CincoDeTiburon.pcapng -q -z follow,tcp,ascii,165
```
- The download response body is a valid PE (save as `RobRunAimBot.exe`).
- The `/stash` request body is the 851-byte encrypted payload (save as
  `exfil_body.bin`), then run Solver B.

---

## 6. Full Answer Key

| # | Answer |
|---|---|
| 1 | `www.w3ch43t3rz.com` |
| 2 | `RobRunAimBot.exe` |
| 3 | `10.0.0.6` |
| 4 | `11164` |
| 5 | `2026-12-07 02:02:40` |
| 6 | `firefox.exe:8368` |
| 7 | `explorer.exe:4680` |
| 8 | `209.94.62.96:4321` |
| 9 | `C:\Users\Blue\Desktop\SECRET.txt` |
| 10 | `H3sN0tC0mingH0m3` |
| 11 | `MomStillThinksImGood123` |

---

## 7. Notes / Gotchas
- **Do not** use `f2` as PPID (it is 160, unrelated) and **do not** read `opt9`
  as a FILETIME (overflows to year 1757). Correct: PID=`f3`, PPID=`opt5`,
  start=`opt9` Unix ns.
- C2 (`10.0.0.6:9876`) ≠ exfil (`209.94.62.96:4321`).
- Process creation (02:02:40) ≠ first C2 contact (02:02:52).
- Encryption is **repeating-key XOR**; a single-byte brute force fails.
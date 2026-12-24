# Echoes in Orbit :  POC (Proof of Concept)
**Challenge:** Echoes in Orbit  
**Target:** `154.57.164.73:37546` | **Flag:** `HTB{2fda463da7b49ea41e7a1bd736747150}`  
**Status:** WORKING :  verified against live target

---

## 1. Purpose

Demonstrate end-to-end exploitation of the spacecraft telecommand interface: synchronize the command counter, then retrieve the flag via `GETFLAG`.

---

## 2. Requirements

- Python 3 (stdlib only: `socket`, `struct`, `re`, `time`)
- TCP reachability to `154.57.164.73:37546` (host/port rotates per instance)

---

## 3. Reproduction

```bash
cd /home/scop/.hermes/cache/scratch/echoes   # or wherever final.py lives
python3 final.py
```

Expected output:
```
[attempt 1] HTB{2fda463da7b49ea41e7a1bd736747150}
RESULT: HTB{2fda463da7b49ea41e7a1bd736747150}
```

---

## 4. POC Walkthrough (what the script does)

### Step 1 :  Connect and read banner

```
CONNECT 154.57.164.73:37546
RECV    "SPACECRAFT LINK ESTABLISHED\nSCID=12 VCID=4 APID=83\nAwaiting telecommand frame...\n"
```

### Step 2 :  Build and send TC frame #1 (BEGIN)

- VCFC = 0
- SpacePacket seq count = 0
- Payload = `0x00:BEGIN` (ASCII, 10 bytes)
- CRC = CRC-16/CCITT-FALSE over body

Frame (hex):
```
000c1016001053c0000009307830303a424547494ea471
```

### Step 3 :  Receive ACK telemetry

Raw telemetry contains embedded printable text:
```
0x01:ACK
```
The ACK consumes counter `0x01`, so the next expected application counter is `0x02`.

### Step 4 :  Build and send TC frame #2 (GETFLAG)

- VCFC = 1
- SpacePacket seq count = 1
- Payload = `0x02:GETFLAG` (ASCII, 12 bytes)
- CRC = CRC-16/CCITT-FALSE over body

Frame (hex):
```
000c1018011053c001000b307830323a474554464c4147ac22
```

### Step 5 :  Receive flag telemetry

Raw telemetry contains:
```
0x03:HTB{2fda463da7b49ea41e7a1bd736747150}
```

Regex `HTB\{[^}\r\n]*\}` extracts:
```
HTB{2fda463da7b49ea41e7a1bd736747150}
```

---

## 5. Key Frame Breakdown

**BEGIN frame** `000c1016001053c0000009307830303a424547494ea471`:

| Bytes | Field | Value |
|---|---|---|
| `00 0c` | word0 SCID | 12 |
| `10 16` | word1 VCID(4) + length | VCID=4, len field |
| `00` | VCFC | 0 |
| `10 53` | SP word0 | version0, type=TC, APID=83 |
| `c0 00` | SP word1 | seq_flags=3, seq_count=0 |
| `00 09` | SP word2 | data length = 10-1 = 9 |
| `30 78 30 30 3a 42 45 47 49 4e` | payload | `0x00:BEGIN` |
| `a4 71` | CRC-16/CCITT-FALSE | |

**GETFLAG frame** `000c1018011053c001000b307830323a474554464c4147ac22`:

| Bytes | Field | Value |
|---|---|---|
| `00 0c` | word0 SCID | 12 |
| `10 18` | word1 VCID(4) + length | VCID=4 |
| `01` | VCFC | 1 |
| `10 53` | SP word0 | APID=83 |
| `c0 01` | SP word1 | seq_flags=3, seq_count=1 |
| `00 0b` | SP word2 | data length = 12-1 = 11 |
| `30 78 30 32 3a 47 45 54 46 4c 41 47` | payload | `0x02:GETFLAG` |
| `ac 22` | CRC-16/CCITT-FALSE | |

---

## 6. Verification

The POC was executed against the live challenge target and returned:
```
HTB{2fda463da7b49ea41e7a1bd736747150}
```

The frame bytes match the independently published known-good frames for this challenge exactly.

---

## 7. Files

- `final.py` :  reproducible solver script (this POC)
- `probe*.py` :  intermediate reverse-engineering probes (discarded)

# HTB No Errors :  Proof of Concept

**Challenge:** No Errors  
**Target:** `154.57.164.65:44234`  
**Flag:** `HTB{c7c8de2dd86323803124539ce3b61f47}`  
**Author:** ktito254  
**Date:** 2026-12-20

---

## 1. Purpose

Demonstrate that a fully valid CCSDS TC transfer frame with a correct CRC-16/CCITT-FALSE Frame Error Control Field (FECF) is accepted by the spacecraft diagnostic service and returns the flag.

---

## 2. The payload (29 bytes, hex)

```
000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc
```

Breakdown:

| Bytes | Field | Meaning |
|-------|-------|---------|
| `00 0c` | TC header word 1 | TFVN=00, bypass=0, ctrl=0, spare=00, SCID=12 |
| `0c 1c` | TC header word 2 | VCID=3, frame_length=28 (=total−1) |
| `00` | Frame sequence number | 0 |
| `10 2a c0 00 00 0f` | Space packet header | type=1 (TC), APID=42, seq-flags=0b11, count=0, data-len=15 |
| `474956452d4d452d5448452d464c4147` | Space packet data | `GIVE-ME-THE-FLAG` (16 bytes) |
| `48 cc` | FECF | CRC-16/CCITT-FALSE over bytes 0–26, big-endian |

---

## 3. Reproduction

### 3.1 Send raw bytes

```bash
python3 - <<'EOF'
import socket

frame = bytes.fromhex(
    "000c0c1c00102ac000000f"
    "474956452d4d452d5448452d464c4147"
    "48cc"
)

r = socket.create_connection(("154.57.164.65", 44234), timeout=10)
r.sendall(frame)
r.settimeout(5)
try:
    print(r.recv(4096).decode())
except socket.timeout:
    print("(no response)")
r.close()
EOF
```

**Expected output:**

```
SPACECRAFT: HTB{c7c8de2dd86323803124539ce3b61f47}
```

### 3.2 Full generator script

See `/tmp/noerrors/solve_final.py` :  contains `ccsds_fecf`, `generate_space_packet`, and `generate_tc_frame`, with an internal assertion `CRC(full_frame) == 0` before sending.

Run:

```bash
python3 /tmp/noerrors/solve_final.py
```

**Expected output:**

```
[*] space_packet (22B): 102ac000000f474956452d4d452d5448452d464c4147
[*] header: 000c0c1c00  fecf: 48cc  frame: 000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc
[*] === No Errors solution frame (...) ===
[*] 000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc
[*] Response: b'SPACECRAFT: HTB{c7c8de2dd86323803124539ce3b61f47}\n'
```

---

## 4. FECF verification (independent)

```python
frame = bytes.fromhex("000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc")
crc = 0xFFFF
for b in frame:
    crc ^= (b << 8)
    for _ in range(8):
        crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else ((crc << 1) & 0xFFFF)
assert crc == 0, "FECF residue is not zero"
print("FECF valid: CRC(full_frame) == 0x0000")
```

---

## 5. What makes this a valid POC

- Frame is built strictly per CCSDS TC Space Data Link Protocol (5-octet transfer frame primary header + nested space packet).
- FECF computed per §4.1.4: CRC-16/CCITT-FALSE, poly `0x1021`, init `0xFFFF`, MSB-first, non-reflected, no final XOR, over header+data, appended big-endian.
- `CRC(full_frame_including_FECF) == 0x0000` confirmed independently.
- Live execution against `154.57.164.65:44234` returned the flag `HTB{c7c8de2dd86323803124539ce3b61f47}`.

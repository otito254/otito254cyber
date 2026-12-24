# HTB No Errors :  RUNBOOK
**Box:** No Errors  
**Track:** HTB Satellite Exploitation (space/ground link)  
**Difficulty:** Easy  
**Target:** `154.57.164.65:44234` (TCP)  
**Status:** SOLVED :  Flag `HTB{c7c8de2dd86323803124539ce3b61f47}`  
**Author:** ktito254  
**Date:** 2026-12-20

---

## 1. Objective

The spacecraft onboard diagnostic service (spacecraft ID 12, APID 42, virtual channel 3) is in **protected transmission mode**. Telemetry frames are validated using the CCSDS TM Frame Error Control Field (FECF), i.e. a CRC-16 per CCSDS TC Space Data Link Protocol §4.1.4.

Goal: construct a **fully valid CCSDS telecommand (TC) transfer frame** wrapping a space packet whose payload is `GIVE-ME-THE-FLAG`, with a correct FECF, and submit it over TCP to receive the flag.

---

## 2. Prerequisites

- Target reachable: `nc -v 154.57.164.65 44234` succeeds.
- Python 3 with `pwntools` (optional; raw `socket` works).
- CCSDS references: TC Space Data Link Protocol (CCSDS 232.0-B), §4.1.2 (transfer frame primary header), §4.1.4 (frame error control field), and the CCSDS Space Packet Protocol.

---

## 3. Protocol layout (wire format)

The final accepted frame is **29 bytes**:

| Offset | Length | Field | Value (hex) | Meaning |
|--------|--------|-------|-------------|---------|
| 0 | 2 | TC primary header word 1 | `00 0c` | TFVN=00, bypass=0, ctrl=0, spare=00, SCID=12 |
| 2 | 2 | TC primary header word 2 | `0c 1c` | VCID=3, frame-length = 28 (total−1) |
| 4 | 1 | Frame sequence number | `00` | seq = 0 |
| 5 | 6 | Space packet primary header | `10 2a c0 00 00 0f` | type=1 (TC), APID=42, seq-flags=0b11, count=0, data-len=15 |
| 11 | 16 | Space packet data | `GIVE-ME-THE-FLAG` | user payload |
| 27 | 2 | FECF (CRC) | `48 cc` | CRC-16/CCITT-FALSE over bytes 0–26, big-endian |

### 3.1 TC Transfer Frame primary header (5 octets)

Bit-packed, MSB-first:

```
word1 (16 bits):
  [2b TFVN=00] [1b bypass=0] [1b ctrl=0] [2b spare=00] [10b SCID=12]
word2 (16 bits):
  [6b VCID=3] [10b frame_length = total_frame_octets − 1]
byte5 (8 bits): frame sequence number = 0
```

**Critical detail:** `frame_length` = total frame length in octets **minus 1**. For our frame: `5 (header) + 22 (space packet) + 2 (FECF) = 29`, so `frame_length = 28` (`0x1c`). Using `len(data)` instead of `total−1` is the #1 reason the server rejects the frame ("No valid TC frame found").

### 3.2 CCSDS Space Packet (nested in the TC data field)

```
word1 (16 bits): [3b version=0] [1b type=1] [1b sec-hdr=0] [11b APID=42]  -> 0x102a
word2 (16 bits): [2b seq-flags=0b11] [14b count=0]                         -> 0xc000
word3 (16 bits): data length = len(payload) − 1 = 15                        -> 0x000f
data:            GIVE-ME-THE-FLAG (16 bytes)
```

`packet_type=1` marks it as a telecommand/application command packet. `seq_flags=0b11` = "no segmentation / single packet".

### 3.3 Frame Error Control Field (FECF) :  §4.1.4

Algorithm: **CRC-16/CCITT-FALSE**
- Polynomial: `x^16 + x^12 + x^5 + 1` → `0x1021`
- Init: `0xFFFF`
- Input reflection: false (MSB-first)
- Output reflection: false
- Final XOR: `0x0000`
- Computed over: **header + data field** (everything except the FECF itself), appended big-endian.

Verification property accepted by the server: `CRC(full_frame_including_FECF) == 0`.

---

## 4. Step-by-step procedure

1. **Probe the target:** `nc -v 154.57.164.65 44234` :  confirm the port is open and note the banner/error style (`MODEM: ...`).
2. **Build the space packet:** APID 42, type 1 (telecommand), sequence flags `0b11`, count 0, payload `GIVE-ME-THE-FLAG`.
3. **Build the TC transfer frame header:** SCID 12, VCID 3, bypass 0, control 0, frame sequence 0, `frame_length = total − 1`.
4. **Compute the FECF:** CRC-16/CCITT-FALSE over `header + space_packet`.
5. **Assemble:** `header + space_packet + FECF (big-endian)`.
6. **Send:** open TCP to `154.57.164.65:44234`, send raw bytes (not hex string unless the service expects it), read response.
7. **Expected success:** `SPACECRAFT: HTB{c7c8de2dd86323803124539ce3b61f47}`.

---

## 5. Solver script (reference)

`/tmp/noerrors/solve_final.py` contains the complete, working generator. Core functions:

- `ccsds_fecf(data)` :  CRC-16/CCITT-FALSE, init 0xFFFF.
- `generate_space_packet(apid, packet_count, payload, packet_type=1, sequence_flags=0b11)`.
- `generate_tc_frame(spacecraft_id, virtual_channel_id, tc_packet_count, payload, bypass_flag=0, control_command_flag=0)` :  sets `frame_length = total − 1`, appends FECF, asserts `CRC(full_frame) == 0`.

Run: `python3 solve_final.py` → prints frame hex and server response.

---

## 6. Common pitfalls (lessons learned)

| Symptom | Cause | Fix |
|---------|-------|-----|
| `MODEM: No valid TC frame found` | Frame too short / header mis-parsed; `frame_length` wrong | Set `frame_length = total_octets − 1` (28), not `len(data)` |
| `MODEM: ... CRC check failed` | Header structurally OK but CRC mismatch | Verify `CRC(header+data+FECF) == 0`; use init 0xFFFF, poly 0x1021, MSB-first |
| Silent drop / no response | Space packet `packet_type` wrong or APID off | Use `packet_type=1`, APID=42 exactly |
| Rejected outright | Using the 6-octet classic/TM header instead of the 5-octet TC header | Use the 5-octet TC transfer frame primary header |

---

## 7. Verification commands

```bash
# Confirm target reachable
nc -v 154.57.164.65 44234 < /dev/null

# Run the solver
python3 /tmp/noerrors/solve_final.py
# Expected: SPACECRAFT: HTB{c7c8de2dd86323803124539ce3b61f47}

# Verify FECF residue independently
python3 - <<'EOF'
f = bytes.fromhex("000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc")
crc = 0xFFFF
for b in f:
    crc ^= b << 8
    for _ in range(8):
        crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
print("%04x" % crc)  # expect 0000
EOF
```

---

## 8. Flag

`HTB{c7c8de2dd86323803124539ce3b61f47}`

---

## 9. References

- CCSDS 232.0-B, TC Space Data Link Protocol, §4.1.2 / §4.1.4
- CCSDS Space Packet Protocol
- Solver: `/tmp/noerrors/solve_final.py`
- Capture: `/tmp/noerrors/solve_final.py` output (frame hex + server response)

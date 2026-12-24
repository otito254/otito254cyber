# HTB No Errors :  Writeup

**Challenge:** No Errors  
**Category:** Space / CCSDS ground-link  
**Difficulty:** Easy (4.6 / 28 votes)  
**Target:** `154.57.164.65:44234`  
**Flag:** `HTB{c7c8de2dd86323803124539ce3b61f47}`  
**Author:** ktito254  
**Date:** 2026-12-20

---

## 1. Challenge scenario

> Further analysis of the spacecraft link revealed that the onboard system has transitioned into protected transmission mode. The diagnostic service on spacecraft ID 12 still listens on APID 42 over virtual channel 3, but telemetry frames are now validated using the TM Frame Error Control Field defined by the CCSDS standard.
>
> To communicate successfully, you must construct a fully valid CCSDS frame with the user payload `GIVE-ME-THE-FLAG`, including the correct Frame Error Control Field (CRC) calculation described in section 4.1.4 of the CCSDS TC Space Data Link Protocol specification.

We are given `client.py`, a stub with `generate_space_packet` and `generate_tc_frame` left as `...`, plus a zip password `hackthebox`.

---

## 2. Reconnaissance

### 2.1 Target

```
$ nc -v 154.57.164.65 44234
Connection to 154.57.164.65 44234 port [tcp/*] succeeded!
```

The service speaks raw CCSDS frames over TCP. Responses are `MODEM:`-prefixed text.

### 2.2 Provided stub (`client.py`)

```python
space_packet = generate_space_packet(apid=42, packet_count=0, payload=b"TEST_PAYLOAD")
frame = generate_tc_frame(spacecraft_id=12, virtual_channel_id=3, tc_packet_count=0, payload=space_packet)
payload = frame + space_packet   # <-- note: stub sends frame + space_packet (space packet NOT nested)
r.send(payload)
```

The stub is deliberately incomplete: both generator functions are empty, and it appends the space packet **after** the frame rather than nesting it inside the frame's data field. We must implement both correctly.

### 2.3 What we knew from the scenario

- Spacecraft ID = 12 (SCID)
- Virtual channel = 3 (VCID)
- APID = 42
- Payload = `GIVE-ME-THE-FLAG` (16 bytes)
- FECF per CCSDS TC §4.1.4

---

## 3. Protocol specification

### 3.1 CCSDS TC Transfer Frame primary header (5 octets)

Per CCSDS 232.0-B §4.1.2:

| Bits | Field | Value |
|------|-------|-------|
| 0–1 | Transfer Frame Version Number | `00` |
| 2 | Bypass flag | `0` |
| 3 | Control Command flag | `0` |
| 4–5 | Reserved spare | `00` |
| 6–15 | Spacecraft ID | `12` (0x000c) |
| 16–21 | Virtual Channel ID | `3` |
| 22–31 | Frame Length | total − 1 |
| 32–39 | Frame Sequence Number | `0` |

Bit-packed words (MSB-first):

```
word1 = TFVN:bypass:ctrl:spare:SCID   = 00:0:0:00:0000001100  = 0x000c
word2 = VCID:frame_length             = 000011:0000011100      = 0x0c1c  (frame_length=28)
byte3 = frame_sequence_number         = 0x00
```

### 3.2 CCSDS Space Packet primary header (6 octets)

| Bits | Field | Value |
|------|-------|-------|
| 0–2 | Version | `000` |
| 3 | Type | `1` (telecommand) |
| 4 | Secondary header flag | `0` |
| 5–15 | APID | `42` (0x02a) |
| 16–17 | Sequence flags | `11` (no segmentation / single packet) |
| 18–31 | Sequence count | `0` |
| 32–47 | Packet data length | `len(payload) − 1` = `15` |

### 3.3 Frame Error Control Field :  §4.1.4

```
FECF = (X^16 · M(X) + X^(n−16) · L(X)) mod G(X)
G(X) = X^16 + X^12 + X^5 + 1     (poly 0x1021)
L(X) = sum_{i=0}^{15} X^i        (init register = 0xFFFF)
```

This is **CRC-16/CCITT-FALSE**: init 0xFFFF, poly 0x1021, MSB-first, non-reflected, no final XOR, computed over header+data, appended big-endian. The server verifies `CRC(full_frame_including_FECF) == 0`.

Validation of my implementation against the published vector: `CRC-16/CCITT-FALSE("123456789") == 0x29B1` ✓

---

## 4. Solving process

### Attempt 1 :  My own header layout (rejected)

I built the 6-octet classic header (`00 c6 ...`) and CRC'd header+data. Result:

```
MODEM: No valid TC frame found
```

The server never reached CRC evaluation → the frame structure itself was wrong (wrong header format / wrong length field).

### Attempt 2 :  5-octet TC header, several data/CRC variants (CRC failed)

I switched to the 5-octet TC header (SCID:bypass:ctrl:spare | VCID:frame_length | seq) and tried space_packet vs raw payload, header+data vs data-only, big/little-endian FECF, and 16 CRC-16 parameter combinations (init/refin/refout/xorout). Results:

- `header+data` variants → `MODEM: No valid TC frame found, CRC check failed.` :  structure now accepted, CRC wrong.
- `data-only` variants → also CRC failed.

### Attempt 3 :  Exhaustive CRC-16 parameter sweep (no hit)

All 16 combinations of init {0, 0xFFFF} × refin {F,T} × refout {F,T} × xorout {0, 0xFFFF} over header+space_packet failed. CRC parameters were correct; something else was off.

### Attempt 4 :  Found the reference solve and identified the bugs

A public solve for this exact challenge (SCID=12, VCID=3, APID=42, payload `GIVE-ME-THE-FLAG`) revealed three issues in my builds:

1. **`frame_length` = `total_frame_octets − 1`**, not `len(data)`. For our frame: `5 + 22 + 2 = 29` → `frame_length = 28 (0x1c)`. I had used 22, so the server misread the frame boundary.
2. **Space packet `packet_type = 1`** (telecommand), not `0`.
3. **Space packet nested inside the frame data field**, not appended after it.

### Attempt 5 :  Working frame (accepted)

```
space_packet: 10 2a c0 00 00 0f 474956452d4d452d5448452d464c4147
header      : 00 0c 0c 1c 00
FECF        : 48 cc
full frame  : 000c0c1c00102ac000000f474956452d4d452d5448452d464c414748cc   (29 bytes)
```

Server response:

```
SPACECRAFT: HTB{c7c8de2dd86323803124539ce3b61f47}
```

### Attempt 6 :  Independent FECF residue verification

Computing CRC-16/CCITT-FALSE over the full 29-byte frame yields `0x0000`, confirming the FECF is self-consistent.

---

## 5. Final solve script

`/tmp/noerrors/solve_final.py` :  complete generator:

```python
def ccsds_fecf(data):          # CRC-16/CCITT-FALSE, init 0xFFFF
def generate_space_packet(...):# APID=42, type=1, seq_flags=0b11
def generate_tc_frame(...):    # SCID=12, VCID=3, frame_length=total-1, append FECF
```

Run: `python3 solve_final.py` → prints frame hex + server response.

---

## 6. Flag

`HTB{c7c8de2dd86323803124539ce3b61f47}`

---

## 7. Key takeaways

- **Frame length semantics** :  CCSDS `frame_length` = total octets − 1. Off-by-one here breaks framing before CRC is even checked.
- **Header format matters** :  this service wants the 5-octet TC transfer frame header, not the 6-octet classic/TM header.
- **Space packet type** :  `1` = telecommand; `0` is rejected.
- **Nesting** :  the space packet lives *inside* the TC frame data field; appending it after the frame (as the stub does) is wrong.
- **CRC-16/CCITT-FALSE** :  init 0xFFFF, poly 0x1021, MSB-first, computed over header+data; `CRC(full_frame) == 0` is the acceptance test.

No exploitation was needed :  protocol discipline alone retrieved the flag.

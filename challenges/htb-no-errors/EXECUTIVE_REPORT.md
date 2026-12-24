# HTB No Errors :  Executive Report

**Challenge:** No Errors  
**Category:** Space / Ground-link protocol (CCSDS)  
**Platform:** Hack The Box :  Satellite Exploitation Track  
**Difficulty:** Easy  
**Target:** `154.57.164.65:44234`  
**Status:** Solved  
**Flag:** `HTB{c7c8de2dd86323803124539ce3b61f47}`  
**Assessed by:** ktito254  
**Date:** 2026-12-20

---

## 1. Summary

The "No Errors" challenge simulates a spacecraft telecommand (TC) link in **protected transmission mode**. The onboard diagnostic service (spacecraft ID 12, APID 42, virtual channel 3) only accepts **fully valid CCSDS transfer frames** whose **Frame Error Control Field (FECF)** :  a CRC-16 per CCSDS TC Space Data Link Protocol §4.1.4 :  validates correctly. A malformed frame is silently rejected with `MODEM: No valid TC frame found`; a structurally valid frame with a bad CRC yields `..., CRC check failed`.

By constructing a spec-compliant TC transfer frame wrapping a CCSDS space packet carrying the payload `GIVE-ME-THE-FLAG`, with a correctly computed FECF, the service responded with the flag.

**Result:** Flag obtained :  `HTB{c7c8de2dd86323803124539ce3b61f47}`.

---

## 2. Technical findings

### 2.1 Protocol stack

| Layer | Protocol | Key parameters |
|-------|----------|----------------|
| Transport | TCP | `154.57.164.65:44234` |
| Data link | CCSDS TC Transfer Frame | 5-octet primary header, SCID=12, VCID=3, Type-AD (bypass=0, ctrl=0) |
| Application | CCSDS Space Packet | APID=42, type=1 (telecommand), single packet (seq flags 0b11) |
| Integrity | Frame Error Control Field | CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, MSB-first, no final XOR) |

### 2.2 The accepted frame (29 bytes)

```
00 0c 0c 1c 00   TC primary header (frame_length = 28 = total − 1)
10 2a c0 00 00 0f  Space packet primary header (APID 42, len 15)
47 49 56 45 2d 4d 45 2d 54 48 45 2d 46 4c 41 47   "GIVE-ME-THE-FLAG"
48 cc   FECF (CRC-16/CCITT-FALSE, big-endian)
```

Independent verification: computing CRC-16/CCITT-FALSE over the full 29-byte frame yields `0x0000`, confirming the FECF is correct.

### 2.3 Root cause of initial failures

Early attempts were rejected because:
1. **Frame length field mis-set** :  `frame_length` must equal `total_frame_octets − 1` (28), not `len(payload)`. An incorrect length causes the server to misread the frame boundary and reject it before CRC evaluation.
2. **Space packet type** :  must be `1` (telecommand/application command), not `0`.
3. **Header format** :  the 5-octet TC transfer frame header is required; the 6-octet classic/TM header is not recognized by this service.

---

## 3. Business impact & relevance

Although framed as a satellite link exercise, the underlying lesson is directly applicable to embedded, ICS/OT, and aerospace environments:

- **Protocol strictness matters.** Many embedded/field devices validate framing and integrity fields before processing payloads. A single miscalculated length or CRC byte causes the entire message to be dropped :  effectively a denial of service for legitimate commands and a barrier to unauthorized injection.
- **Integrity fields are an enforcement boundary.** The FECF acts as a gatekeeper: without the correct CRC, the spacecraft never reaches application-layer logic. This mirrors real-world systems where message authentication codes (MACs) or CRCs gate access to safety-critical functions.
- **Precision in bit-packed headers.** Space and OT protocols pack multiple fields into single octets. Off-by-one bit errors (e.g. misplacing SCID or VCID) render messages invalid :  a common source of both operational faults and failed intrusion attempts.

---

## 4. Recommendations

For organizations operating satellite, aerospace, or OT ground links:

1. **Validate framing and integrity on receipt.** Reject messages with invalid CRCs/lengths before application-layer processing (defense in depth).
2. **Fuzz framing fields independently.** Test length fields, sequence counters, APID/VCID, and CRC handling to ensure malformed frames cannot confuse the receiver into partial processing.
3. **Document exact wire formats.** Ambiguity in bit-packed header layout (e.g. field ordering, length-field semantics) is a frequent source of interoperability failures and exploitation opportunities.
4. **Treat protected/telecommand links as authenticated channels.** If a service accepts raw framed commands over TCP, ensure the framing integrity check is bound to source authentication so that a valid CRC alone is insufficient to execute commands.

---

## 5. Conclusion

The challenge was solved by building a spec-compliant CCSDS TC transfer frame with a correct CRC-16/CCITT-FALSE FECF. No vulnerability exploitation was required :  success depended entirely on protocol discipline (correct header bit-packing, length-field semantics, and CRC parameters). The flag `HTB{c7c8de2dd86323803124539ce3b61f47}}` was retrieved from the spacecraft diagnostic service.

The actual flag is `HTB{c7c8de2dd86323803124539ce3b61f47}`.

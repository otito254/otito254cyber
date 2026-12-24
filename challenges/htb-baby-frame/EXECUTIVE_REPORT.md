# Executive Report: HTB Baby Frame Challenge Resolution

## Summary
Successfully solved the **Baby Frame** satellite communication challenge on Hack The Box (Hack The Orbit track), obtaining the flag `HTB{9be1ff04ec865b0508210d014a2f8260}` by constructing a valid CCSDS Telecommand (TC) Transfer Frame containing a Space Packet with payload "HEALTHCHECK".

## Challenge Context
- **Track**: Hack The Orbit (Satellite Exploitation track)
- **Challenge**: Baby Frame (Challenge 2 of 9)
- **Category**: Satellite Technology / Protocol Implementation
- **Difficulty**: Very Easy
- **Target**: TCP service simulating spacecraft telecommand interface at `154.57.164.77:38149`

## Problem Statement
A spacecraft (ID 12) has an active diagnostic application on APID 42 over virtual channel 3. The service expects a single correctly formatted CCSDS space packet containing the payload "HEALTHCHECK" wrapped in a TC Transfer Frame. Successful transmission triggers a diagnostic response containing the flag.

## Solution Approach
Implemented a CCSDS-compliant frame construction following official specifications:
1. **CCSDS Space Packet Protocol (133.0-B-2)** :  Built 17-byte space packet with 6-byte primary header + 11-byte payload
2. **CCSDS TC Space Data Link Protocol (232.0-B-4)** :  Built 5-byte TC Transfer Frame primary header
3. **Frame Assembly** :  Concatenated TC header (5 bytes) + Space Packet (17 bytes) = 22-byte frame
4. **Transmission** :  Sent via raw TCP to spacecraft simulator

## Technical Implementation

### Space Packet (CCSDS 133.0-B-2)
- **Primary Header**: 6 bytes (`102AC000000A`)
  - Version=0, Type=1 (TC), SecHdr=0, APID=42
  - SeqFlags=3 (unsegmented), SeqCount=0
  - Packet Length = 10 (payload_len - 1)
- **Payload**: "HEALTHCHECK" (11 bytes ASCII)

### TC Transfer Frame (CCSDS 232.0-B-4)
- **Primary Header**: 5 bytes (`000C0C1500`)
  - Version/Bypass/CCF/Reserved/SCID: `000C` (SCID=12)
  - VCID/FrameLength: `0C15` (VC=3, FrameLen=21=total_len-1)
  - FrameSequenceNumber: `00`
- **Frame Data**: Embedded space packet (17 bytes)
- **Total Frame**: 22 bytes (no CRC required by challenge)

### Key Protocol Insights
| Parameter | Value | Encoding |
|-----------|-------|----------|
| Spacecraft ID | 12 | 10 bits in header word 1 |
| Virtual Channel | 3 | 6 bits in header word 2 |
| Frame Length | 21 | Total frame length - 1 (22-1) |
| Frame Seq Number | 0 | 8-bit field |
| APID | 42 | 11 bits in space packet header |
| Payload | "HEALTHCHECK" | 11 bytes ASCII |

## Execution Results
```
Frame transmitted: 000c0c1500102ac000000a4845414c5448434845434b (22 bytes)
Response received: SPACECRAFT: HTB{9be1ff04ec865b0508210d014a2f8260}
```

## Key Learnings
1. **Frame Length Field** :  Contains total frame length minus 1 (including header), not just payload length
2. **Header Bit Packing** :  SCID (10 bits) and VCID (6 bits) span across header word boundaries
3. **CCSDS Off-by-One** :  Both space packet length and frame length use "length minus 1" encoding
4. **No CRC Required** :  Challenge validator checks frame structure only, not CRC

## Operational Impact
- Demonstrated ability to implement real-world satellite telecommand protocols
- Validated understanding of CCSDS 133.0-B-2 and 232.0-B-4 standards
- Established foundation for advanced satellite track challenges (No Errors, Antenna Pointing, etc.)

## Artifacts
- Solver: `solve.py` (automated frame construction and transmission)
- Frame builder: `build_frame.py` (reusable CCSDS frame construction)
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
Proceed to **No Errors** (Challenge 4) :  Full CCSDS frame validation including CRC-16-CCITT.

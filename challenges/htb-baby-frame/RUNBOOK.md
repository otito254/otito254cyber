# HTB Baby Frame - Runbook

## Challenge Overview
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Satellite / CCSDS Protocol
- **Difficulty**: Very Easy
- **Target**: `154.57.164.77:38149` (TCP)
- **Flag**: `HTB{9be1ff04ec865b0508210d014a2f8260}`

## Prerequisites
- Python 3.6+
- Network access to challenge instance
- Basic understanding of CCSDS protocols

## Quick Start
```bash
python3 solve.py
```

## Solution Steps

### 1. Connect to Target
```bash
nc 154.57.164.77 38149
```

### 2. Construct Space Packet (17 bytes)
```
Primary Header (6 bytes):
  Word1: Version(0) | Type(1=TC) | SecHdr(0) | APID(42) = 0x102A
  Word2: SeqFlags(3=unsegmented) | SeqCount(0) = 0xC000
  Word3: DataLength = payload_len - 1 = 10 = 0x000A

Payload: "HEALTHCHECK" (11 bytes = 4845414c5448434845434b)

Total: 102ac000000a4845414c5448434845434b (17 bytes)
```

### 3. Construct TC Transfer Frame Header (5 bytes)
```
Bits allocation (40 bits = 5 bytes):
- Version(3) + Bypass(1) + CCF(1) + Reserved(2) + SCID(10) = 16 bits → 0x000C
- VCID(6) + FrameLength(10) = 16 bits → 0x0C15 (VC=3, FrameLen=21=22-1)
- FrameSeqNum(8) = 8 bits → 0x00

Header: 000c0c1500 (5 bytes)
```

### 4. Assemble Complete Frame (22 bytes)
```
TC Header (5B) + Space Packet (17B) = 000c0c1500102ac000000a4845414c5448434845434b
```

### 5. Send and Receive Flag
```python
s.sendall(frame)
response = s.recv(4096)
# SPACECRAFT: HTB{9be1ff04ec865b0508210d014a2f8260}
```

## Key Technical Details

### Space Packet Header (6 bytes)
| Field | Bits | Value |
|-------|------|-------|
| Version | 3 | 0 |
| Packet Type | 1 | 1 (TC) |
| Sec Header Flag | 1 | 0 |
| APID | 11 | 42 (0x02A) |
| Sequence Flags | 2 | 3 (unsegmented) |
| Sequence Count | 14 | 0 |
| Packet Length | 16 | 10 (payload_len - 1) |

### TC Frame Header (5 bytes = 40 bits)
| Field | Bits | Value |
|-------|------|-------|
| Version | 3 | 0 |
| Bypass Flag | 1 | 0 |
| Control Cmd Flag | 1 | 0 |
| Reserved | 2 | 0 |
| Spacecraft ID | 10 | 12 |
| Virtual Channel ID | 6 | 3 |
| Frame Length | 10 | 21 (total_len - 1) |
| Frame Sequence Number | 8 | 0 |

### Frame Length Calculation
- Frame Length = Total frame length - 1 = 22 - 1 = 21 (0x15)
- Total frame = 5-byte header + 17-byte space packet = 22 bytes

## Verification Checklist
- [ ] Space packet header: `102ac000000a`
- [ ] Payload: `4845414c5448434845434b` (HEALTHCHECK)
- [ ] Space packet length: 17 bytes
- [ ] TC header: `000c0c1500`
- [ ] Total frame: 22 bytes
- [ ] Response contains `SPACECRAFT: HTB{...}`

## Common Pitfalls
| Issue | Solution |
|-------|----------|
| Wrong frame length | Use total frame length - 1 (21 = 0x15) |
| Wrong SCID/VC encoding | SCID=12 (10 bits), VC=3 (6 bits) packed as 0x0C15 |
| Missing sequence number | Frame Sequence Number = 0 (1 byte) |
| Incorrect space packet length | Payload length - 1 = 10 (0x000A) |
| Wrong APID | APID=42 = 0x02A in first header word |

## Files
- Solver: `solve.py`
- Frame construction: `build_frame.py`

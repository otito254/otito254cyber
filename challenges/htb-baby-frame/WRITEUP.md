# HTB Baby Frame :  Writeup

## Challenge Information
- **Name**: Baby Frame
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Satellite / CCSDS Protocol
- **Difficulty**: Very Easy
- **Target**: `154.57.164.77:38149` (TCP)

## Description
A recently recovered experimental spacecraft broadcasting under spacecraft ID 12 has entered visibility range. Ground telemetry suggests that one onboard diagnostic application remains active on APID 42 over virtual channel 3. Mission operators believe the service is waiting for a single correctly formatted CCSDS space packet containing the user payload HEALTHCHECK.

Your task is to establish communication with the spacecraft and trigger the diagnostic response.

Relevant protocol specifications:
- CCSDS Space Packet Protocol (133.0-B-2)
- CCSDS TC Space Data Link Protocol (232.0-B-4)

## Solution Overview

### Protocol Stack
The challenge requires implementing two CCSDS protocols:
1. **Space Packet Protocol (133.0-B-2)** :  Application layer packet format
2. **TC Space Data Link Protocol (232.0-B-4)** :  Link layer transfer frame format

The solution involves:
1. Building a CCSDS Space Packet with payload "HEALTHCHECK"
2. Wrapping it in a TC Transfer Frame
3. Sending the complete frame via TCP

### Space Packet Construction (CCSDS 133.0-B-2)

The Space Packet Primary Header is 6 bytes (three 16-bit words):

```
Word 1 (16 bits): Version(3) | Type(1) | SecHdr(1) | APID(11)
Word 2 (16 bits): SeqFlags(2) | SeqCount(14)
Word 3 (16 bits): PacketLength(16)
```

**Field Values:**
- Version = 0
- Packet Type = 1 (Telecommand)
- Secondary Header Flag = 0
- APID = 42 (0x02A)
- Sequence Flags = 3 (0b11 = standalone/unsegmented packet)
- Sequence Count = 0
- Packet Length = Payload Length - 1 = 11 - 1 = 10 (0x000A)

**Packed Header (big-endian):**
```
Word1 = (0<<13) | (1<<12) | (0<<11) | 42 = 0x102A
Word2 = (3<<14) | 0 = 0xC000
Word3 = 10 = 0x000A
Header = 102AC000000A
```

**Payload:** "HEALTHCHECK" = `4845414C5448434845434B` (11 bytes)

**Complete Space Packet (17 bytes):**
```
102AC000000A4845414C5448434845434B
```

### TC Transfer Frame (CCSDS 232.0-B-4)

The TC Transfer Frame Primary Header is 5 bytes (40 bits):

```
Bits allocation:
- Version(3) + Bypass(1) + CCF(1) + Reserved(2) + SCID(10) = 16 bits
- VCID(6) + FrameLength(10) = 16 bits
- FrameSequenceNumber(8) = 8 bits
Total: 40 bits = 5 bytes
```

**Field Values:**
- Version = 0
- Bypass Flag = 0
- Control Command Flag = 0
- Reserved = 0
- Spacecraft ID = 12
- Virtual Channel ID = 3
- Frame Length = Total Frame Length - 1 = 22 - 1 = 21 (0x015)
- Frame Sequence Number = 0

**Packed Header (big-endian):**
```
Word1 = (0<<13)|(0<<12)|(0<<11)|(0<<9)|12 = 0x000C
Word2 = (3<<10) | 21 = 0x0C15
Word3 = 0 = 0x00
Header = 000C0C1500
```

**Frame Length Calculation:**
- Total Frame = TC Header (5) + Space Packet (17) = 22 bytes
- Frame Length Field = Total Length - 1 = 21 (0x0015)

### Complete TC Frame (22 bytes)
```
TC Header (5B)     + Space Packet (17B)
000C0C1500         + 102AC000000A4845414C5448434845434B
= 000C0C1500102AC000000A4845414C5448434845434B
```

### Transmission
Send the complete 22-byte frame via TCP to the spacecraft simulator. No CRC is required for this challenge (the validator checks frame structure only).

## Python Solver

```python
#!/usr/bin/env python3
import socket
import struct

def build_space_packet(apid=42, payload=b"HEALTHCHECK"):
    """Build CCSDS Space Packet per 133.0-B-2"""
    word1 = (0 << 13) | (1 << 12) | (0 << 11) | (apid & 0x7FF)
    word2 = (0b11 << 14) | 0  # SeqFlags=3 (unsegmented), SeqCount=0
    word3 = len(payload) - 1  # Packet length = payload_len - 1
    header = struct.pack('>HHH', word1, word2, word3)
    return header + payload

def build_tc_frame(spacecraft_id=12, virtual_channel=3, payload=b""):
    """Build TC Transfer Frame Primary Header per 232.0-B-4"""
    # Word1: Version(3)=0, Bypass(1)=0, CCF(1)=0, Reserved(2)=0, SCID(10)
    word1 = spacecraft_id & 0x3FF
    # Word2: VCID(6) | FrameLength(10) where FrameLength = total_len - 1
    total_len = 5 + len(payload)  # TC header (5) + payload
    frame_len = total_len - 1
    word2 = ((virtual_channel & 0x3F) << 10) | (frame_len & 0x3FF)
    # Word3: Frame Sequence Number (8 bits)
    word3 = 0
    header = struct.pack('>HHB', word1, word2, word3)
    return header + payload

def solve(host, port):
    space_packet = build_space_packet(42, b"HEALTHCHECK")
    frame = build_tc_frame(12, 3, space_packet)
    
    with socket.create_connection((host, port), timeout=5) as s:
        s.sendall(frame)
        response = s.recv(4096)
        return response.decode()

if __name__ == "__main__":
    print(solve("154.57.164.77", 38149))
```

### Execution
```bash
$ python3 solve.py
SPACECRAFT: HTB{9be1ff04ec865b0508210d014a2f8260}
```

## Flag
`HTB{9be1ff04ec865b0508210d014a2f8260}`

## Key Technical Insights

### 1. Frame Length Field
The Frame Length field in the TC header contains the **total frame length minus 1** (including the 5-byte header), not just the payload length. For our 22-byte frame: 22 - 1 = 21 = 0x015.

### 2. Bit Packing Across Word Boundaries
The SCID (10 bits) and VCID (6 bits) span across the 16-bit header word boundary:
- Word 1 (bits 15-0): Version/Bypass/CCF/Reserved + SCID[9:0]
- Word 2 (bits 15-0): VCID[5:0] + FrameLength[9:0]

### 3. CCSDS Off-by-One Encoding
Both protocols use "length minus 1" encoding:
- Space Packet Length = Payload Length - 1
- TC Frame Length = Total Frame Length - 1

### 3. No CRC Required
The challenge validator only checks frame structure and field values. The Frame Error Control Field (CRC-16) is not validated in this challenge.

## Common Pitfalls

| Pitfall | Correct Approach |
|---------|------------------|
| Frame Length = payload length | Frame Length = total frame length - 1 |
| SCID/VC in separate bytes | Packed across 16-bit word boundaries |
| Space Packet Length = payload length | Space Packet Length = payload length - 1 |
| Missing Frame Sequence Number | Include 1-byte sequence number (0) |
| Wrong APID encoding | APID in bits 10-0 of first space packet word |

## Next Challenges
- **No Errors** :  Full CCSDS frame with CRC-16-CCITT validation
- **Antenna Pointing** :  Real-time satellite tracking
- **Groundstation Breach** :  Mission control dashboard exploitation

## Flag
`HTB{9be1ff04ec865b0508210d014a2f8260}`

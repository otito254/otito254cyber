# HTB Baby Frame :  Proof of Concept

## Working Exploit

### Complete Solver (`solve.py`)
```python
#!/usr/bin/env python3
"""
HTB Baby Frame :  Automated Solver
Builds CCSDS Space Packet + TC Transfer Frame, sends via TCP.
"""

import socket
import struct
import sys

def build_space_packet(apid: int, payload: bytes) -> bytes:
    """Build CCSDS Space Packet per 133.0-B-2"""
    # Word1: Version(3)=0, Type(1)=1(TC), SecHdr(1)=0, APID(11)
    word1 = (0 << 13) | (1 << 12) | (0 << 11) | (apid & 0x7FF)
    # Word2: SeqFlags(2)=3 (unsegmented), SeqCount(14)=0
    word2 = (0b11 << 14) | 0
    # Word3: Packet Length = payload_len - 1
    word3 = len(payload) - 1
    header = struct.pack('>HHH', word1, word2, word3)
    return header + payload

def build_tc_frame(spacecraft_id: int, virtual_channel: int, payload: bytes) -> bytes:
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

def solve(host: str, port: int) -> str:
    space_packet = build_space_packet(42, b"HEALTHCHECK")
    frame = build_tc_frame(12, 3, space_packet)
    
    with socket.create_connection((host, port), timeout=5) as s:
        s.sendall(frame)
        response = s.recv(4096)
        return response.decode()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <host> <port>")
        sys.exit(1)
    print(solve(sys.argv[1], int(sys.argv[2])))
```

### Usage
```bash
python3 solve.py 154.57.164.77 38149
# Output: SPACECRAFT: HTB{9be1ff04ec865b0508210d014a2f8260}
```

---

## Manual Verification

### 1. Space Packet Construction
```python
import struct

apid = 42
payload = b"HEALTHCHECK"

word1 = (0 << 13) | (1 << 12) | (0 << 11) | apid  # 0x102A
word2 = (3 << 14) | 0                              # 0xC000
word3 = len(payload) - 1                           # 0x000A

space_header = struct.pack('>HHH', word1, word2, word3)
space_packet = space_header + payload
# 102ac000000a4845414c5448434845434b (17 bytes)
```

### 2. TC Frame Construction
```python
spacecraft_id = 12
virtual_channel = 3
payload = space_packet

total_len = 5 + len(payload)  # 22
frame_len = total_len - 1     # 21 = 0x0015

word1 = spacecraft_id & 0x3FF                    # 0x000C
word2 = ((virtual_channel & 0x3F) << 10) | frame_len  # 0x0C15
word3 = 0                                         # 0x00

tc_header = struct.pack('>HHB', word1, word2, word3)  # 000c0c1500
frame = tc_header + space_packet
# 000c0c1500102ac000000a4845414c5448434845434b (22 bytes)
```

### 3. Transmission
```bash
# Using netcat
echo -ne '\x00\x0c\x0c\x15\x00\x10\x2a\xc0\x00\x00\x0a\x48\x45\x41\x4c\x54\x48\x43\x48\x45\x43\x4b' | nc 154.57.164.77 38149

# Or Python one-liner
python3 -c "
import socket, struct
space_pkt = struct.pack('>HHH', 0x102a, 0xc000, 0x000a) + b'HEALTHCHECK'
frame = struct.pack('>HHB', 12, (3<<10)|21, 0) + space_pkt
s = socket.create_connection(('154.57.164.77', 38149))
s.sendall(frame)
print(s.recv(4096).decode())
"
```

---

## Frame Structure Reference

### Space Packet (17 bytes)
| Offset | Field | Value | Hex |
|--------|-------|-------|-----|
| 0-1 | Word1 | Version=0, Type=1, SecHdr=0, APID=42 | 10 2A |
| 2-3 | Word2 | SeqFlags=3, SeqCount=0 | C0 00 |
| 4-5 | Word3 | Packet Length = 10 | 00 0A |
| 6-16 | Payload | "HEALTHCHECK" | 48 45 41 4C 54 48 43 48 45 43 4B |

### TC Transfer Frame (22 bytes)
| Offset | Field | Value | Hex |
|--------|-------|-------|-----|
| 0-1 | Word1 | Ver=0, Bypass=0, CCF=0, Res=0, SCID=12 | 00 0C |
| 2-3 | Word2 | VCID=3, FrameLen=21 | 0C 15 |
| 4 | Word3 | Frame Seq Num = 0 | 00 |
| 5-21 | Space Packet | (17 bytes) | 10 2A C0 00 00 0A 48 45 41 4C 54 48 43 48 45 43 4B |

### Complete Frame (22 bytes)
```
00 0C 0C 15 00 10 2A C0 00 00 0A 48 45 41 4C 54 48 43 48 45 43 4B
```

---

## Verification Checklist

- [ ] Space Packet header: `102AC000000A`
- [ ] Payload: `4845414C5448434845434B` (HEALTHCHECK)
- [ ] Space Packet length: 17 bytes
- [ ] TC Header: `000C0C1500` (5 bytes)
- [ ] Frame Length field: 21 (0x0015 = 22-1)
- [ ] Frame Sequence Number: 0
- [ ] Total frame: 22 bytes
- [ ] Response: `SPACECRAFT: HTB{...}`

---

## Key Technical Details

### Space Packet Header (CCSDS 133.0-B-2)
```
 0                   1                   2                   3
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |Ver|Type|SHF|               APID (11 bits)                     |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |SeqFlags|          Packet Sequence Count (14 bits)            |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |            Packet Length (16 bits) = DataLen - 1             |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

### TC Frame Header (CCSDS 232.0-B-4)
```
 0                   1                   2                   3                   4
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |Ver|Byp|CCF|Res|      Spacecraft ID (10 bits)                          |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |    VCID (6b)    |          Frame Length (10 bits) = TotalLen - 1     |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |         Frame Sequence Number (8 bits)                                |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

---

## Flag
`HTB{9be1ff04ec865b0508210d014a2f8260}`

---

## Dependencies
```bash
# Standard library only (socket, struct)
python3 solve.py <host> <port>
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection timeout | Start instance from HTB web UI first |
| "No valid TC frame" | Check frame length field = total_len - 1 |
| Wrong flag | Verify APID=42, SCID=12, VC=3, payload=HEALTHCHECK |
| Struct pack errors | Use `>HHH` for space packet, `>HHB` for TC header |
| Byte order | All fields big-endian (network order) |

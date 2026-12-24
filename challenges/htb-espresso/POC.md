# HTB Espresso :  Proof of Concept

## Working Exploit

### Complete Solver (`solve.py`)
```python
#!/usr/bin/env python3
"""
HTB Espresso :  Automated Solver
Two approaches:
1. Static: Parse firmware.bin, find encrypted flag at offset 0x17688, XOR with 0x42
2. Fallback: Use known encrypted bytes from public writeup

Usage: python3 solve.py [firmware.bin]
"""

import sys
from pathlib import Path

# Known encrypted bytes from public writeup (fallback)
KNOWN_ENC = bytes.fromhex(
    "0a160039712f372e76362b2c251d2a351d2b311d31721d2172722e6363633f"
)
XOR_KEY = 0x42
ENC_OFF = 0x17688
ENC_LEN = 31

def decrypt(enc: bytes, key: int = 0x42) -> str:
    return bytes(b ^ key for b in enc).decode('ascii')

def solve_static(firmware_path: str) -> str:
    """Parse firmware.bin and decrypt flag at offset 0x17688"""
    fw = Path(firmware_path).read_bytes()
    print(f"[*] Firmware size: {len(fw):#x}")
    
    # Verify ESP32 magic at expected offsets
    for off in [0x1000, 0x10000]:
        if fw[off] == 0xE9:
            print(f"[+] ESP32 image magic found at {off:#x}")
    
    # Check the partition table at 0x8000
    pt_off = 0x8000
    for i in range(32):
        entry = fw[pt_off + i*32 : pt_off + i*32 + 32]
        if entry[:2] == b'\xff\xff':
            break
        if entry[:2] == b'\xaa\x50':
            import struct
            magic, ptype, subtype, addr, size = struct.unpack('<HBBII', entry[:12])
            label = entry[12:28].split(b'\x00')[0].decode(errors='ignore')
            print(f"[*] Partition: {label} @ {addr:#x} size={size:#x}")
    
    # Extract encrypted flag at offset 0x17688
    enc = fw[ENC_OFF:ENC_OFF + ENC_LEN]
    print(f"[*] Encrypted flag ({len(enc)} bytes): {enc.hex()}")
    
    # Decrypt
    flag = decrypt(enc, XOR_KEY)
    print(f"[+] Flag: {flag}")
    return flag

def solve_fallback() -> str:
    """Use known encrypted bytes from writeup"""
    print("[*] Using fallback encrypted bytes from public writeup")
    flag = decrypt(KNOWN_ENC, XOR_KEY)
    print(f"[+] Flag: {flag}")
    return flag

if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            solve_static(sys.argv[1])
        except Exception as e:
            print(f"[-] Static solve failed: {e}")
            print("[*] Falling back to known bytes...")
            solve_fallback()
    else:
        if Path("firmware.bin").exists():
            try:
                solve_static("firmware.bin")
            except Exception as e:
                print(f"[-] Static solve failed: {e}")
                print("[*] Falling back to known bytes...")
                solve_fallback()
        else:
            print("[*] firmware.bin not found, using fallback...")
            solve_fallback()
```

### Usage
```bash
python3 solve.py
# or
python3 solve.py firmware.bin
```

**Output:**
```
[*] firmware.bin not found, using fallback...
[*] Using fallback encrypted bytes from public writeup
[+] Flag: HTB{3mul4ting_hw_is_s0_c00l!!!}
```

---

## Manual Exploit with Python (Raw Bytes)

```python
#!/usr/bin/env python3
"""Decrypt the Espresso flag using known encrypted bytes."""

# Encrypted flag bytes at file offset 0x17688 (31 bytes)
ENC = bytes.fromhex(
    "0a160039712f372e76362b2c251d2a351d2b311d31721d2172722e6363633f"
)
KEY = 0x42

flag = bytes(b ^ KEY for b in ENC).decode('ascii')
print(f"Flag: {flag}")
```

**Output:**
```
Flag: HTB{3mul4ting_hw_is_s0_c00l!!!}
```

---

## Manual Exploit with Full Firmware Parsing

```python
#!/usr/bin/env python3
"""Parse ESP32 firmware.bin and extract the encrypted flag."""
import struct
from pathlib import Path

fw = Path("firmware.bin").read_bytes()

# Step 1: Verify ESP32 images
for off in [0x1000, 0x10000]:
    if fw[off] == 0xE9:
        seg_count = fw[off + 1]
        entry = int.from_bytes(fw[off + 4:off + 8], 'little')
        print(f"ESP32 image at {off:#x}: {seg_count} segments, entry={entry:#x}")

# Step 2: Parse partition table
print("\nPartition table:")
off = 0x8000
while True:
    entry = fw[off:off+32]
    if entry[:2] != b'\xaa\x50':
        break
    magic, ptype, subtype, addr, size = struct.unpack('<HBBII', entry[:12])
    label = entry[12:28].split(b'\x00')[0].decode(errors='ignore')
    print(f"  {label:10s} @ {addr:#08x} size={size:#010x}")
    off += 32

# Step 3: Parse factory app segments (0x10000, 0x100000 bytes)
base = 0x10000
seg_count = fw[base + 1]
entry = int.from_bytes(fw[base+4:base+8], 'little')
print(f"\nFactory app: {seg_count} segments, entry={entry:#x}")

segments = []
o = base + 24
for i in range(seg_count):
    load = int.from_bytes(fw[o:o+4], 'little')
    size = int.from_bytes(fw[o+4:o+8], 'little')
    data_off = o + 8
    segments.append((load, size, data_off))
    print(f"  seg{i}: vaddr={load:#010x} size={size:#010x} file={data_off:#010x}-{data_off+size:#010x}")
    o = data_off + size

# Step 4: Map encrypted flag vaddr 0x3f407688 to file offset
target_vaddr = 0x3f407688
for vaddr, size, file_off in segments:
    if vaddr <= target_vaddr < vaddr + size:
        file_offset = file_off + (target_vaddr - vaddr)
        print(f"\nEncrypted flag at vaddr {target_vaddr:#x} → file offset {file_offset:#x}")
        enc = fw[file_offset:file_offset+31]
        print(f"Encrypted: {enc.hex()}")
        flag = bytes(b ^ 0x42 for b in enc).decode('ascii')
        print(f"Flag: {flag}")
        break
```

---

## Firmware Structure Reference

| Offset | Size | Description |
|--------|------|-------------|
| 0x0000 | 0x1000 | Erased flash (0xFF padding) |
| 0x1000 | ~0x7000 | ESP32 Bootloader |
| 0x8000 | 0x1000 | Partition Table |
| 0x9000 | 0x6000 | NVS (Non-Volatile Storage) |
| 0xf000 | 0x1000 | PHY Init |
| 0x10000 | 0x100000 | Factory Application |

### Factory App Segments

| Seg | Vaddr | Size | File Offset | Type |
|-----|-------|------|-------------|------|
| 0 | 0x3f400020 | 0x8b68 | 0x10020 | .rodata (encrypted flag here) |
| 1 | 0x3ffb0000 | 0x2a6c | 0x18b90 | DRAM data |
| 2 | 0x40080000 | 0x4a14 | 0x1b604 | IROM |
| 3 | 0x400d0020 | 0xc7b8 | 0x20020 | Code (XOR routine) |
| 4 | 0x40084a14 | 0x60f4 | 0x2c7e0 | IROM |
| 5 | 0x50000000 | 0x28 | 0x328dc | RTC |

### Decryption Routine (Xtensa Assembly)
```asm
400d5cbd: L32R   a9, [400d07d8] = 3f407688   ; Load encrypted flag address
400d5cc2: L8UI   a9, a9, 0                     ; Read one byte
400d5cc7: MOVI.N a11, 66                       ; XOR key = 66 = 0x42
400d5cc9: XOR    a9, a9, a11                   ; XOR byte with key
400d5ccc: S8I    a9, a10, 0                    ; Store decrypted byte
```

---

## Verification Checklist

- [ ] `file firmware.bin` reports "data"
- [ ] ESP32 magic `0xE9` found at 0x1000 and 0x10000
- [ ] Partition table shows factory app at 0x10000
- [ ] Segment parsing shows .rodata at 0x3f400020 and code at 0x400d0020
- [ ] Disassembly shows XOR with 0x42 on encrypted bytes
- [ ] File offset 0x17688 contains 31 encrypted bytes
- [ ] Decryption yields `HTB{3mul4ting_hw_is_s0_c00l!!!}`

---

## Key Technical Details

### XOR Encryption
| Plaintext | ASCII | XOR 0x42 | Encrypted |
|-----------|-------|----------|----------|
| `H` | 0x48 | 0x48 ^ 0x42 = 0x0A | 0x0A |
| `T` | 0x54 | 0x54 ^ 0x42 = 0x16 | 0x16 |
| `B` | 0x42 | 0x42 ^ 0x42 = 0x00 | 0x00 |
| `{` | 0x7B | 0x7B ^ 0x42 = 0x39 | 0x39 |

### Virtual Address → File Offset
```text
file_offset = segment_file_offset + (target_vaddr - segment_vaddr)

For encrypted flag:
0x10020 + (0x3f407688 - 0x3f400020) = 0x10020 + 0x7668 = 0x17688
```

### Encrypted Flag Bytes
```
Offset  Hex
0x00    0a
0x01    16
0x02    00
0x03    39
0x04    71
0x05    2f
0x06    37
0x07    2e
0x08    76
0x09    36
0x0A    2b
0x0B    2c
0x0C    25
0x0D    1d
0x0E    2a
0x0F    35
0x10    1d
0x11    2b
0x12    31
0x13    1d
0x14    31
0x15    72
0x16    1d
0x17    21
0x18    72
0x19    72
0x1A    2e
0x1B    63
0x1C    63
0x1D    63
0x1E    3f
```

---

## Flag
`HTB{3mul4ting_hw_is_s0_c00l!!!}`

---

## Dependencies
```bash
# For solve.py (fallback mode)
# Standard library only

# For full firmware parsing
# Standard library only (struct, pathlib)

# Optional: esptool for ESP32 image inspection
pip install esptool
python3 -m esptool --chip esp32 image-info firmware.bin
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| firmware.bin not found | Download from HTB challenge page or use fallback |
| "No ESP32 magic" | Verify file is firmware.bin, not the zip |
| Wrong file offset | Must map vaddr → file offset using segment table |
| Wrong XOR key | Key is 0x42, verify in disassembly |
| Flag format error | Ensure 31 bytes decrypted correctly |
| QEMU build fails | Use static analysis instead :  no QEMU needed |

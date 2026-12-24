# HTB Espresso :  Runbook

## Challenge Overview
- **Platform**: HackTheBox
- **Category**: Hardware / Reverse Engineering (Firmware)
- **Difficulty**: Very Easy
- **Target File**: `firmware.bin` (4 MB ESP32 firmware image)
- **Flag**: `HTB{3mul4ting_hw_is_s0_c00l!!!}`

## Prerequisites
- Python 3
- (Optional) esptool for ESP32 image parsing
- (Optional) Espressif QEMU for full emulation approach

## Quick Start
```bash
python3 solve.py [firmware.bin]
```

If firmware.bin is not provided, the solver uses known encrypted bytes from public writeups.

## Solution Steps

### 1. Initial Recon
```bash
file firmware.bin
# Output: data (not recognized :  normal for raw firmware)

strings -n 6 firmware.bin | grep -iE "flag|clone|emulat|espresso|HTB"
```

**Key strings found:**
```
flag did not generate correctly
It seems you are running the firmware on cloned hardware
Buy the real hardware, or perhaps try to emulate it. ;)
```

These confirm:
1. Flag is generated at runtime (not stored in plaintext)
2. Anti-clone / anti-emulation check exists
3. Hint: "try to emulate it"

### 2. Identify Firmware Format
```bash
python3 -c "
with open('firmware.bin','rb') as f:
    data = f.read()
# First non-FF byte
i = 0
while i < len(data) and data[i] == 0xFF:
    i += 1
print('First non-FF at:', hex(i))
print(data[i:i+16].hex())
"
```

**Result:**
```
First non-FF at: 0x1000
e90302 440608 40ee
```

- `0x1000` = ESP32 bootloader start
- `0xE9` = ESP32 image magic
- `0x10000` = Factory application start

### 3. Parse Partition Table
```python
import struct
data = open('firmware.bin','rb').read()
off = 0x8000
while True:
    entry = data[off:off+32]
    if entry[:2] != b'\xaa\x50':
        break
    magic, ptype, subtype, addr, size = struct.unpack('<HBBII', entry[:12])
    label = entry[12:28].split(b'\x00')[0].decode()
    print(hex(addr), hex(size), label)
    off += 32
```

**Output:**
```
0x9000   0x6000   nvs
0xf000   0x1000   phy_init
0x10000  0x100000 factory   ← Main application
```

### 4. Parse Application Segments
```python
base = 0x10000
seg_count = data[base + 1]
o = base + 24
for i in range(seg_count):
    load = int.from_bytes(data[o:o+4], 'little')
    size = int.from_bytes(data[o+4:o+8], 'little')
    data_off = o + 8
    print(f"seg{i}: vaddr={load:#x} size={size:#x} file={data_off:#x}")
    o = data_off + size
```

**Key segments:**
| Seg | Vaddr | Size | File | Purpose |
|-----|-------|------|------|---------|
| 0 | 0x3f400020 | 0x8b68 | 0x10020-0x18b88 | .rodata (encrypted flag here) |
| 3 | 0x400d0020 | 0xc7b8 | 0x20020-0x2c7d8 | Code (XOR routine here) |

### 5. Reverse the XOR Routine
Disassemble the code segment (segment 3 at vaddr 0x400d0020). Look for the flag generation logic:

```asm
400d5cbd: L32R   a9, [400d07d8] = 3f407688   ; Load encrypted flag address
400d5cc2: L8UI   a9, a9, 0                     ; Read one encrypted byte
400d5cc7: MOVI.N a11, 66                       ; Load XOR key (66 = 0x42)
400d5cc9: XOR    a9, a9, a11                   ; XOR byte with key
400d5ccc: S8I    a9, a10, 0                    ; Store decrypted byte
```

**Key finding:**
- Encrypted flag virtual address: `0x3f407688`
- XOR key: `0x42` (decimal 66)
- Encryption: single-byte XOR

### 6. Map Virtual Address to File Offset
```text
file_offset = seg0_file_offset + (target_vaddr - seg0_vaddr)
            = 0x10020 + (0x3f407688 - 0x3f400020)
            = 0x17688
```

### 7. Decrypt the Flag
```python
enc_off = 0x17688
enc_len = 31
key = 0x42
enc = fw[enc_off:enc_off + enc_len]
flag = bytes(b ^ key for b in enc)
print(flag.decode())
```

**Encrypted bytes (31 bytes):**
```
0a160039712f372e76362b2c251d2a351d2b311d31721d2172722e6363633f
```

**Decrypted flag:**
```
HTB{3mul4ting_hw_is_s0_c00l!!!}
```

## Alternative Approach: Emulation

### Build Espressif QEMU
```bash
git clone https://github.com/espressif/qemu.git
cd qemu
./configure --target-list=xtensa-softmmu --enable-gcrypt
make -j$(nproc)
```

### Run Firmware
```bash
qemu/build/qemu-system-xtensa \
  -machine esp32 \
  -drive file=firmware.bin,if=mtd,format=raw \
  -nographic \
  -serial mon:stdio
```

The QEMU ESP32 emulator satisfies the eFuse hardware check, and the firmware prints the flag over UART.

## Verification Checklist
- [ ] `file firmware.bin` reports "data"
- [ ] ESP32 magic `0xE9` found at 0x1000 and 0x10000
- [ ] Partition table shows factory app at 0x10000
- [ ] Disassembly shows XOR with 0x42 on encrypted bytes
- [ ] File offset 0x17688 contains encrypted flag
- [ ] Decryption yields `HTB{...}`

## Common Pitfalls
| Issue | Solution |
|-------|----------|
| `strings` shows no flag | Flag is XOR-encrypted, not plaintext |
| Searching wrong offset | Encrypted flag at file offset 0x17688, not vaddr 0x3f407688 |
| Wrong XOR key | Key is 0x42 (decimal 66), verify in disassembly |
| Overcomplicating emulation | Static reversing is sufficient for this challenge |
| Missing the secret | Encrypted flag is in .rodata segment 0 |

## Files
- Solver: `solve.py` (static analysis with fallback)
- This runbook

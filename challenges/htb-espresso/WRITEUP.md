# HTB Espresso :  Writeup

## Challenge Information
- **Name**: Espresso
- **Platform**: HackTheBox
- **Category**: Hardware / Firmware Reverse Engineering
- **Difficulty**: Very Easy
- **Target**: `firmware.bin` (4 MB ESP32 firmware image)

## Description
Someone leaked the new Espresso firmware, can you try to figure out what it does?

You are provided with a single file: `firmware.bin` (4 MiB).

The objective is to analyze the firmware, understand what it does, and extract the flag.

## Solution Overview

### The Target
The file is a raw ESP32 flash dump containing:
- Bootloader at 0x1000
- Partition table at 0x8000
- NVS partition at 0x9000
- PHY init at 0xf000
- Factory application at 0x10000 (1 MB)

### Key Strings
```
flag did not generate correctly
It seems you are running the firmware on cloned hardware
Buy the real hardware, or perhaps try to emulate it. ;)
```

These strings reveal:
1. The firmware performs a hardware authenticity check (anti-clone)
2. The flag is generated at runtime (not stored in plaintext)
3. A hint: "try to emulate it"

### Key Insight
The challenge can be solved **statically** without emulation. The flag is encrypted with a single-byte XOR and stored in the .rodata segment. The decryption routine is in the code segment. Once you find both, you can decrypt the flag offline.

## Step-by-Step Solution

### Step 1: Initial Recon
```bash
file firmware.bin
# Output: data

strings -n 6 firmware.bin | grep -iE "flag|clone|emulat|espresso|HTB"
# Found the three suspicious strings above
```

### Step 2: Identify ESP32 Format
```python
with open('firmware.bin','rb') as f:
    data = f.read()

# First non-FF byte
i = 0
while i < len(data) and data[i] == 0xFF:
    i += 1
print('First non-FF at:', hex(i))
# Output: 0x1000
```

- 0x1000 bytes of 0xFF = erased flash padding
- First real data at 0x1000 = ESP32 bootloader
- Magic byte `0xE9` = ESP32 image signature

### Step 3: Parse Partition Table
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
0x10000  0x100000 factory   ← Main app
```

### Step 4: Parse Application Segments
```python
base = 0x10000
seg_count = data[base + 1]
entry = int.from_bytes(data[base+4:base+8], 'little')
print(f"Entry: {entry:#x}, Segments: {seg_count}")

o = base + 24
for i in range(seg_count):
    load = int.from_bytes(data[o:o+4], 'little')
    size = int.from_bytes(data[o+4:o+8], 'little')
    data_off = o + 8
    print(f"seg{i}: vaddr={load:#x} size={size:#x} file={data_off:#x}")
    o = data_off + size
```

**Output:**
```
seg0: vaddr=0x3f400020 size=0x8b68 file=0x10020-0x18b88   ← .rodata
seg1: vaddr=0x3ffb0000 size=0x2a6c file=0x18b90-0x1b5fc   ← DRAM data
seg2: vaddr=0x40080000 size=0x4a14 file=0x1b604-0x20018   ← IROM
seg3: vaddr=0x400d0020 size=0xc7b8 file=0x20020-0x2c7d8   ← Code
seg4: vaddr=0x40084a14 size=0x60f4 file=0x2c7e0-0x328d4   ← IROM
seg5: vaddr=0x50000000 size=0x28   file=0x328dc-0x32904   ← RTC
```

### Step 5: Reverse the Decryption Routine
The code in segment 3 (vaddr 0x400d0020) contains the flag generation logic. Disassemble it and look for the XOR operation.

Key instructions:
```asm
400d5cbd: L32R   a9, [400d07d8] = 3f407688   ; Load encrypted flag address
400d5cc2: L8UI   a9, a9, 0                     ; Read one byte
400d5cc7: MOVI.N a11, 66                       ; XOR key = 66 = 0x42
400d5cc9: XOR    a9, a9, a11                   ; XOR
400d5ccc: S8I    a9, a10, 0                    ; Store result
```

**This is a single-byte XOR with key 0x42.**

### Step 6: Locate the Encrypted Flag
The encrypted flag is at virtual address `0x3f407688` in segment 0 (.rodata, vaddr 0x3f400020, file 0x10020).

```text
file_offset = 0x10020 + (0x3f407688 - 0x3f400020)
            = 0x10020 + 0x7668
            = 0x17688
```

### Step 7: Decrypt the Flag
```python
enc_off = 0x17688
enc_len = 31
key = 0x42

fw = open('firmware.bin','rb').read()
enc = fw[enc_off:enc_off + enc_len]
flag = bytes(b ^ key for b in enc)
print(flag.decode())
```

**Encrypted bytes (31 bytes):**
```
0a 16 00 39 71 2f 37 2e 76 36 2b 2c 25 1d 2a 35
1d 2b 31 1d 31 72 1d 21 72 72 2e 63 63 63 3f
```

**Decrypted flag:**
```
HTB{3mul4ting_hw_is_s0_c00l!!!}
```

## Flag
`HTB{3mul4ting_hw_is_s0_c00l!!!}`

## Alternative Approach: Emulation

The challenge hint "try to emulate it" suggests running the firmware on an ESP32 emulator.

### Build Espressif QEMU
```bash
git clone https://github.com/espressif/qemu.git
cd qemu
./configure --target-list=xtensa-softmmu --enable-gcrypt
make -j$(nproc)
```

### Run the Firmware
```bash
qemu/build/qemu-system-xtensa \
  -machine esp32 \
  -drive file=firmware.bin,if=mtd,format=raw \
  -nographic \
  -serial mon:stdio
```

The QEMU ESP32 emulator passes the eFuse hardware check, and the firmware prints the flag over UART:

```
main: HTB{3mul4ting_hw_is_s0_c00l!!!}
```

## Why `strings` Alone Failed
The flag is XOR-encrypted:
- Plaintext `H` (0x48) XOR key 0x42 = 0x0A
- Plaintext `T` (0x54) XOR key 0x42 = 0x16
- Plaintext `B` (0x42) XOR key 0x42 = 0x00

The encrypted bytes `0a 16 00 39 ...` do not look like readable text, so `strings` ignores them.

## Key Technical Insights

### 1. ESP32 Firmware Structure
- Bootloader at 0x1000 (magic 0xE9)
- Partition table at 0x8000 (magic 0xAA50)
- Application at 0x10000
- Each app segment has: vaddr (4 bytes), size (4 bytes), data offset (vaddr + 8)

### 2. Virtual Address to File Offset Mapping
For segment with file start F and vaddr start V:
```text
file_offset = F + (target_vaddr - V)
```

### 3. XOR Decryption
Single-byte XOR is self-inverse:
```text
encrypted = plaintext ^ key
plaintext = encrypted ^ key
```

### 4. Anti-Emulation Red Herring
The firmware has anti-clone logic (eFuse MAC check), but the flag generation code is present and decryptable statically. The anti-emulation check only affects runtime execution, not the static data.

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Only using `strings` | Flag is XOR-encrypted, not plaintext |
| Searching wrong offset | Encrypted flag at file offset 0x17688 |
| Wrong XOR key | Key is 0x42 (verify in disassembly) |
| Ignoring segment mapping | Must convert vaddr to file offset |
| Overcomplicating emulation | Static analysis is sufficient |

## Methodology for Similar Challenges
1. Run `file` and `strings` for initial reconnaissance
2. Identify firmware format and magic bytes
3. Parse partition tables (ESP32, UBI, etc.)
4. Extract the application region
5. Parse segments to map vaddr ↔ file offset
6. Disassemble the code to find encryption/decryption routines
7. Extract encrypted data and reverse the algorithm
8. Decrypt and verify the flag format

## Flag
`HTB{3mul4ting_hw_is_s0_c00l!!!}`

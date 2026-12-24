# Executive Report: HTB Espresso Challenge Resolution

## Summary
Successfully solved the **Espresso** firmware reverse engineering challenge on Hack The Box, obtaining the flag `HTB{3mul4ting_hw_is_s0_c00l!!!}` by analyzing a leaked ESP32 firmware image and discovering a single-byte XOR encryption scheme protecting the flag.

## Challenge Context
- **Category**: Hardware / Firmware Reverse Engineering
- **Difficulty**: Very Easy
- **Target**: `firmware.bin` (4 MB ESP32 flash dump)
- **Platform**: Hack The Box

## Problem Statement
A leaked ESP32 firmware image was provided. The challenge requires understanding what the firmware does and extracting the hidden flag. The firmware contains anti-clone logic and runtime flag generation, but the flag is recoverable through static analysis.

## Solution Approach
1. **Firmware Identification** :  Recognized ESP32 image format via magic bytes (0xE9) at flash offsets 0x1000 and 0x10000
2. **Partition Analysis** :  Parsed ESP32 partition table at 0x8000 to locate the factory application (0x10000-0x110000)
3. **Segment Mapping** :  Parsed application image segments to map virtual addresses to file offsets
4. **Code Reverse Engineering** :  Disassembled the application code to find the flag decryption routine (single-byte XOR with 0x42)
5. **Flag Extraction** :  Located encrypted flag at file offset 0x17688, decrypted via XOR 0x42

## Technical Implementation

### Firmware Structure
| Component | Offset | Size | Purpose |
|-----------|--------|------|---------|
| Bootloader | 0x1000 | ~0x7000 | ESP32 second-stage bootloader |
| Partition Table | 0x8000 | 0x1000 | ESP32 partition entries |
| NVS | 0x9000 | 0x6000 | Non-volatile storage |
| PHY Init | 0xf000 | 0x1000 | WiFi PHY calibration |
| Factory App | 0x10000 | 0x100000 | Main application (target) |

### Decryption Logic
The firmware contains a routine that:
1. Reads encrypted bytes from .rodata (virtual address 0x3f407688, file offset 0x17688)
2. XORs each byte with 0x42 (decimal 66)
3. Writes decrypted bytes to output buffer
4. Prints the result over UART

### Key Code (Xtensa disassembly)
```
400d5cbd: L32R   a9, [400d07d8] = 3f407688
400d5cc2: L8UI   a9, a9, 0
400d5cc7: MOVI.N a11, 66
400d5cc9: XOR    a9, a9, a11
400d5ccc: S8I    a9, a10, 0
```

### Flag Encryption
| Component | Value |
|-----------|-------|
| XOR Key | 0x42 (66 decimal) |
| Encrypted Length | 31 bytes |
| Encrypted Start | File offset 0x17688 |
| Encryption | Single-byte XOR |

### Encrypted Bytes (hex)
```
0a 16 00 39 71 2f 37 2e 76 36 2b 2c 25 1d 2a 35
1d 2b 31 1d 31 72 1d 21 72 72 2e 63 63 63 3f
```

## Execution Results
```
Decrypted flag: HTB{3mul4ting_hw_is_s0_c00l!!!}
```

## Security Implications
1. **Firmware Analysis**: Demonstrated ability to reverse ESP32 firmware images
2. **Embedded Security**: Revealed that simple XOR obfuscation is insufficient for flag protection
3. **Anti-Analysis Bypass**: The "anti-emulation" check can be bypassed via static analysis
4. **IoT Security**: Highlights common weaknesses in firmware flag protection

## Key Learnings
1. ESP32 firmware has predictable structure (bootloader, partition table, application)
2. Virtual addresses must be mapped to file offsets using segment tables
3. XOR encryption is trivial to reverse when the key is known
4. "Anti-emulation" hints may be red herrings :  static analysis often suffices
5. The .rodata segment contains encrypted data; the code segment contains the decryption routine

## Operational Impact
- Established methodology for firmware reverse engineering challenges
- Validated understanding of ESP32 image format and partition tables
- Demonstrated that XOR obfuscation can be quickly broken with static analysis

## Artifacts
- Solver: `solve.py` (static analysis with fallback)
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For future firmware challenges:
1. Start with `file`, `strings`, and hex dump analysis
2. Use esptool or custom parsers for ESP32 images
3. Map virtual addresses to file offsets using segment tables
4. Look for encryption/decryption routines in the code segment
5. Try static analysis before complex emulation

## Flag
`HTB{3mul4ting_hw_is_s0_c00l!!!}`

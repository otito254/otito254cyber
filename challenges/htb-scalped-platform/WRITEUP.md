# HTB Scalped Platform :  Writeup

## Challenge Information
- **Name**: Scalped Platform
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Hardware / Forensics
- **Difficulty**: Very Easy
- **Target**: U-Boot serial console of damaged flatsat OBC

## Description
A satellite On-Board Computer (OBC) was recovered from a damaged flatsat, but critical components are missing and the system can no longer complete its boot sequence. While the hardware appears unusable, traces of its previous configuration may still remain. Investigate the abandoned onboard computer and recover what was left behind.

## Solution Overview

### Understanding the Environment
Connecting via `nc <IP> <PORT>` drops you into a **U-Boot 2026.04** serial console:
```
U-Boot 2026.04-rc5-00011-gc24a72c35abe (Mar 30 2026 - 09:57:49 +0100)
DRAM:  512 MiB
Flash: 64 MiB
Loading Environment from EEPROM...  *** Warning - EEPROM erased, fallback to other I2C bus
Loading Environment from EEPROM...  *** Warning - bad CRC, using default environment

Scanning for bootflows in all bootdevs
mmc0: no card present
mmc1: no card present
sf0: SPI bus probe failed
usb0: (not available)

No bootflows found
=> 
```

Key observations:
1. **Boot devices missing**: MMC (SD cards), SPI flash, USB :  all absent
2. **EEPROM warnings**: Environment loading fails from primary, falls back to secondary I2C bus
3. **U-Boot prompt** (`=>`) :  interactive shell for hardware exploration

### Initial Recon: Environment Variables
```bash
=> printenv
```
Critical finding:
```
env_offset=0x800
```
This tells us where the U-Boot environment (and potentially other data) is stored in EEPROM.

### I2C Bus Enumeration
```bash
=> i2c bus
Bus 0:  I2C bus 0
Bus 1:  I2C bus 1

=> i2c probe 0
Valid chip addresses: 50 18

=> i2c probe 1
Valid chip addresses: 50 18 68
```

| Address | Device | Bus | Purpose |
|---------|--------|-----|---------|
| 0x50 | EEPROM (24Cxx) | 0, 1 | Primary persistent storage |
| 0x18 | Board ID | 0, 1 | Manufacturing/static data |
| 0x68 | RTC (DS3231/PCF8563) | 1 only | Real-time clock |

**Key insight**: 0x50 is the standard I2C address for 24Cxx series EEPROMs. Both buses have one.

### I2C Addressing Mode
EEPROMs (24C256/512+) require **2-byte (word) addressing**:
```bash
=> i2c olen 0x50 2
```
Without this, reads return garbage because the EEPROM interprets the offset as 1-byte.

### Data Recovery: Encrypted Flag (Bus 1)
```bash
=> i2c bus 1
=> i2c olen 0x50 2
=> i2c read 0x50 0x800 64
```
Reads 64 bytes from offset `0x800` (the `env_offset`). Output contains:
```
encrypted_flag=ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928
```
This is 64 hex chars = 32 bytes = **2 AES-256 blocks**.

### Data Recovery: AES Key & IV (Bus 0)
```bash
=> i2c bus 0
=> i2c olen 0x50 2
=> i2c read 0x50 0x100 64
```
Output contains:
```
AES_KEY=095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629
IV=6de582e144380b3b0a62857373c74b44
AES_MODE=CBC
```
- **Key**: 32 bytes (256-bit) = 64 hex chars
- **IV**: 16 bytes (128-bit) = 32 hex chars
- **Mode**: CBC

### Decryption (AES-256-CBC + PKCS#7)
```python
from Crypto.Cipher import AES

key = bytes.fromhex("095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629")
iv = bytes.fromhex("6de582e144380b3b0a62857373c74b44")
ct = bytes.fromhex("ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928")

cipher = AES.new(key, AES.MODE_CBC, iv)
pt = cipher.decrypt(ct)

# Strip PKCS#7 padding
flag = pt[:-pt[-1]].decode()
print(flag)  # HTB{33pr0m_d035n7_f0rg37!}
```

Or using OpenSSL:
```bash
echo "ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928" | xxd -r -p | \
openssl enc -d -aes-256-cbc -K 095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629 \
-iv 6de582e144380b3b0a62857373c74b44 -nosalt -nopad | \
python3 -c "import sys; d=sys.stdin.buffer.read(); print(d[:-d[-1]].decode())"
```

### Flag
`HTB{33pr0m_d035n7_f0rg37!}`

Leetspeak for **"eeprom doesn't forget"** :  the challenge name was the hint.

## Automated Solver
```python
#!/usr/bin/env python3
import socket, re, sys
from Crypto.Cipher import AES

HOST, PORT = sys.argv[1], int(sys.argv[2])

def send_cmd(sock, cmd):
    sock.sendall((cmd + "\n").encode())
    data = b""
    while b"=> " not in data:
        data += sock.recv(4096)
    return data.decode()

s = socket.create_connection((HOST, PORT), timeout=10)
_ = s.recv(4096)  # banner

# Get env_offset
out = send_cmd(s, "printenv")
env_offset = int(re.search(r'env_offset=0x([0-9a-f]+)', out).group(1), 16)

# Read encrypted flag from Bus 1
send_cmd(s, "i2c bus 1")
send_cmd(s, "i2c olen 0x50 2")
out = send_cmd(s, f"i2c read 0x50 {hex(env_offset)} 64")
ct_hex = re.search(r'encrypted_flag=([0-9a-f]+)', out).group(1)

# Read key/IV from Bus 0
send_cmd(s, "i2c bus 0")
send_cmd(s, "i2c olen 0x50 2")
out = send_cmd(s, "i2c read 0x50 0x100 64")
key_hex = re.search(r'AES_KEY=([0-9a-f]+)', out).group(1)
iv_hex = re.search(r'IV=([0-9a-f]+)', out).group(1)

# Decrypt
key = bytes.fromhex(key_hex)
iv = bytes.fromhex(iv_hex)
ct = bytes.fromhex(ct_hex)
pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
flag = pt[:-pt[-1]].decode()
print(flag)
```

## Common Pitfalls
| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Not setting `i2c olen 0x50 2` | Garbage reads (1-byte vs 2-byte addressing) | Always set 2-byte for EEPROMs |
| Wrong offset | Reading wrong data | Use `env_offset` from `printenv` |
| Not stripping PKCS#7 | Garbage flag | `pt[:-pt[-1]]` |
| Single bus | Missing key or ciphertext | Check both buses (0 and 1) |

## Technical Details

### I2C EEPROM (24Cxx) Addressing
- **24C256/512**: 2-byte address (16-bit)
- `i2c olen <addr> <len>` sets address byte length
- `len=2` → 2-byte (word) addressing

### U-Boot Environment Storage
- `env_offset` = location in EEPROM where environment variables stored
- Typically 0x800 or 0x1000
- Environment includes `encrypted_flag` variable

### AES-256-CBC
- Key: 32 bytes (256 bits)
- IV: 16 bytes (128 bits)
- PKCS#7 padding: last byte = padding length
- CBC mode requires IV for first block

### Flag Meaning
`HTB{33pr0m_d035n7_f0rg37!}` → "eeprom doesn't forget"
- EEPROM = Electrically Erasable Programmable Read-Only Memory
- Non-volatile; survives power loss and board damage
- Even "erased" EEPROMs may retain data (bad CRC warning)

## Next Challenge
**Antenna Pointing** (Challenge 8) :  Satellite attitude determination and control.

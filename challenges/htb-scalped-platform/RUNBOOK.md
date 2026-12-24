# HTB Scalped Platform - Runbook

## Challenge Overview
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Hardware / Forensics
- **Difficulty**: Very Easy
- **Target**: U-Boot serial console of damaged flatsat OBC
- **Flag**: `HTB{33pr0m_d035n7_f0rg37!}`

## Prerequisites
- Network access to challenge instance (spawned via HTB web UI)
- `nc` (netcat) or Python sockets
- `openssl` or Python `pycryptodome` for AES decryption
- Basic U-Boot command knowledge

## Quick Start
```bash
# 1. Start instance from HTB web UI → get IP:PORT
# 2. Connect
nc <IP> <PORT>

# 3. Follow runbook steps below
```

## Runbook Steps

### Phase 1: Initial Access & Enumeration
```bash
# Connect to U-Boot console
nc <IP> <PORT>

# Check environment variables
printenv
# Key finding: env_offset=0x800

# List I2C buses
i2c bus

# Probe Bus 0
i2c probe 0
# Expected: 0x50 (EEPROM), 0x18 (board ID)

# Probe Bus 1
i2c probe 1
# Expected: 0x50 (EEPROM), 0x18 (board ID), 0x68 (RTC)
```

### Phase 2: Data Recovery - Encrypted Flag
```bash
# Select Bus 1 (where encrypted flag resides)
i2c bus 1

# Set 2-byte addressing mode for EEPROM
i2c olen 0x50 2

# Read from env_offset (0x800) - 64 bytes
i2c read 0x50 0x800 64

# Output contains:
# encrypted_flag=ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928
```

### Phase 3: Data Recovery - AES Key/IV
```bash
# Select Bus 0 (where key material resides)
i2c bus 0

# Set 2-byte addressing mode
i2c olen 0x50 2

# Read from offset 0x100 - 64 bytes
i2c read 0x50 0x100 64

# Output contains:
# AES_KEY=095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629
# IV=<revealed_in_read>
# AES_MODE=CBC
```

### Phase 4: Decryption
```bash
# Using openssl
openssl enc -d -aes-256-cbc -K <AES_KEY> -iv <IV> -in <(echo "<encrypted_flag>" | xxd -r -p) -nosalt -nopad

# Or using Python
python3 -c "
from Crypto.Cipher import AES
key = bytes.fromhex('095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629')
iv = bytes.fromhex('<IV_FROM_EEPROM>')
ct = bytes.fromhex('ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928')
pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
print(pt[:-pt[-1]].decode())
"
# Flag: HTB{33pr0m_d035n7_f0rg37!}
```

## Key U-Boot I2C Commands
| Command | Purpose |
|---------|---------|
| `i2c bus <n>` | Select I2C bus (0 or 1) |
| `i2c probe` | Scan for devices on current bus |
| `i2c olen <addr> <len>` | Set address length (1 or 2 bytes) |
| `i2c read <addr> <offset> <count>` | Read bytes from device |

## Verification Checklist
- [ ] Instance started from HTB web UI
- [ ] Connected to U-Boot prompt (`=>`)
- [ ] `env_offset=0x800` confirmed via `printenv`
- [ ] Bus 0: 0x50 (EEPROM), 0x18 (board ID) found
- [ ] Bus 1: 0x50 (EEPROM), 0x18 (board ID), 0x68 (RTC) found
- [ ] Encrypted flag read from Bus 1 @ 0x800
- [ ] AES_KEY + IV read from Bus 0 @ 0x100
- [ ] Decryption yields `HTB{33pr0m_d035n7_f0rg37!}`

## Common Issues
| Issue | Solution |
|-------|----------|
| Connection refused | Instance not started; click "Start Instance" on HTB page |
| `i2c read` returns garbage | Use `i2c olen 0x50 2` for 2-byte addressing |
| Wrong offset | Use `env_offset` from `printenv` (typically 0x800) |
| Decryption fails | Verify IV is from same EEPROM read; check PKCS#7 padding |

## Files
- Solver script: `solve_scalped.py` (Python automation)
- Decryption: `decrypt_flag.py`

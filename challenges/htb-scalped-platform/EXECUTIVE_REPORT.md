# Executive Report: HTB Scalped Platform Challenge Resolution

## Summary
Successfully solved the **Scalped Platform** hardware forensics challenge on Hack The Box (Hack The Orbit track), recovering the flag `HTB{33pr0m_d035n7_f0rg37!}` from a simulated damaged satellite On-Board Computer (OBC).

## Challenge Context
- **Track**: Satellite Exploitation (Challenge 7 of 9)
- **Category**: Hardware / Forensics
- **Difficulty**: Very Easy
- **Target**: U-Boot serial console of a damaged flatsat OBC (`154.57.x.x:xxxxx`)
- **Scenario**: Critical components missing (MMC, SPI flash, USB); boot sequence fails; investigate persistent storage remnants

## Problem Statement
A satellite OBC was recovered from a damaged flatsat. Missing components prevent normal boot, but configuration traces may survive in I2C EEPROMs. Objective: access the U-Boot console, enumerate I2C devices, recover encrypted flag and AES key material, decrypt to obtain flag.

## Solution Approach
1. **Instance Provisioning** :  Spawn dedicated challenge instance via HTB web UI
2. **U-Boot Access** :  Connect via TCP to exposed serial console
3. **Environment Recon** :  `printenv` reveals `env_offset=0x800`
4. **I2C Enumeration** :  Probe buses 0 and 1; identify EEPROMs (0x50), board IDs (0x18), RTC (0x68)
5. **Data Recovery** :  Read encrypted flag from Bus 1 EEPROM @ offset 0x800; read AES key/IV from Bus 0 EEPROM @ offset 0x100
6. **Decryption** :  AES-256-CBC with PKCS#7 padding yields flag

## Technical Highlights
| Aspect | Implementation |
|--------|----------------|
| Interface | Raw TCP to U-Boot serial console |
| Storage | I2C EEPROMs (24Cxx series) on two buses |
| Addressing | 2-byte (word) addressing for EEPROMs |
| Crypto | AES-256-CBC with PKCS#7 padding |
| Key Management | Key and IV stored in separate EEPROM (Bus 0) from ciphertext (Bus 1) |

## Execution Results
```
U-Boot Console Access:     SUCCESS
I2C Enumeration (Bus 0):   0x50 (EEPROM), 0x18 (board ID)
I2C Enumeration (Bus 1):   0x50 (EEPROM), 0x18 (board ID), 0x68 (RTC)
Encrypted Flag Recovery:   64 hex chars (32 bytes = 2 AES blocks)
AES Key/IV Recovery:       32-byte key + 16-byte IV + mode=CBC
Decryption:                SUCCESS → HTB{33pr0m_d035n7_f0rg37!}
```

## Key Learnings
1. **EEPROMs survive board damage** :  Non-volatile I2C EEPROMs retain data even when boot devices (MMC, SPI, USB) are missing
2. **U-Boot env_offset** :  Points to persistent environment storage location in EEPROM
3. **I2C addressing modes** :  EEPROMs require 2-byte addressing (`i2c olen 0x50 2`)
4. **Key separation** :  Ciphertext and key material stored on different I2C buses (defense-in-depth simulation)
3. **Flag is leetspeak** :  "eeprom doesn't forget" → `33pr0m_d035n7_f0rg37!`

## Operational Impact
- Demonstrates hardware-level forensics on satellite OBC
- Validates I2C bus enumeration and EEPROM data recovery techniques
- Shows importance of secure key storage separation (even if simulated)
- Establishes foundation for advanced satellite hardware challenges

## Artifacts
- Solver: `solve_scalped.py` (automated TCP + I2C + decryption)
- Decryption script: `decrypt_flag.py`
- Runtime: ~2 minutes end-to-end

## Recommendation
Proceed to **Antenna Pointing** (Challenge 8) :  satellite attitude determination and control.

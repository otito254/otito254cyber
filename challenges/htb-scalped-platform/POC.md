# HTB Scalped Platform :  Proof of Concept

## Working Exploit / Solver

### Complete Automated Solver (`solve_scalped.py`)
```python
#!/usr/bin/env python3
"""
HTB Scalped Platform :  Automated Solver
Connects to U-Boot console, enumerates I2C, recovers flag/key, decrypts.
"""

import socket
import re
import sys
from Crypto.Cipher import AES

def send_cmd(sock, cmd, expect=b"=> "):
    """Send command and wait for prompt."""
    sock.sendall((cmd + "\n").encode())
    data = b""
    while expect not in data:
        chunk = sock.recv(4096)
        if not chunk:
            break
        data += chunk
    return data.decode(errors='ignore')

def solve(host, port):
    sock = socket.create_connection((host, port), timeout=10)
    
    # Read initial banner
    _ = sock.recv(4096)
    
    # 1. Get env_offset from environment
    out = send_cmd(sock, "printenv")
    m = re.search(r'env_offset=0x([0-9a-f]+)', out)
    if not m:
        print("[-] env_offset not found")
        return None
    env_offset = int(m.group(1), 16)
    print(f"[+] env_offset = {hex(env_offset)}")
    
    # 2. Read encrypted flag from Bus 1 EEPROM @ env_offset
    send_cmd(sock, "i2c bus 1")
    send_cmd(sock, "i2c olen 0x50 2")  # 2-byte addressing for EEPROM
    out = send_cmd(sock, f"i2c read 0x50 {hex(env_offset)} 64")
    
    m = re.search(r'encrypted_flag=([0-9a-f]+)', out)
    if not m:
        print("[-] encrypted_flag not found")
        print(f"    Output: {out}")
        return None
    ct_hex = m.group(1)
    print(f"[+] Encrypted flag: {ct_hex}")
    
    # 3. Read AES key and IV from Bus 0 EEPROM @ 0x100
    send_cmd(sock, "i2c bus 0")
    send_cmd(sock, "i2c olen 0x50 2")
    out = send_cmd(sock, "i2c read 0x50 0x100 64")
    
    m = re.search(r'AES_KEY=([0-9a-f]+)', out)
    if not m:
        print("[-] AES_KEY not found")
        return None
    key_hex = m.group(1)
    
    m = re.search(r'IV=([0-9a-f]+)', out)
    if not m:
        print("[-] IV not found")
        return None
    iv_hex = m.group(1)
    
    print(f"[+] AES_KEY: {key_hex}")
    print(f"[+] IV: {iv_hex}")
    
    # 4. Decrypt (AES-256-CBC + PKCS#7)
    key = bytes.fromhex(key_hex)
    iv = bytes.fromhex(iv_hex)
    ct = bytes.fromhex(ct_hex)
    
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    
    # Strip PKCS#7 padding
    flag = pt[:-pt[-1]].decode()
    print(f"\n*** FLAG: {flag} ***")
    return flag

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <host> <port>")
        sys.exit(1)
    solve(sys.argv[1], int(sys.argv[2]))
```

### Usage
```bash
# 1. Start instance on HTB web UI → get IP:PORT
# 2. Install dependencies
python3 -m venv venv
./venv/bin/pip install pycryptodome

# 3. Run solver
./venv/bin/python solve_scalped.py 154.57.x.x 39879
```

### Expected Output
```
[+] env_offset = 0x800
[+] Encrypted flag: ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928
[+] AES_KEY: 095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629
[+] IV: 6de582e144380b3b0a62857373c74b44

*** FLAG: HTB{33pr0m_d035n7_f0rg37!} ***
```

---

## Manual Step-by-Step (Netcat)

### 1. Connect
```bash
nc <IP> <PORT>
```

### 2. Initial Recon
```bash
=> printenv
# Note: env_offset=0x800

=> i2c bus
Bus 0:  I2C bus 0
Bus 1:  I2C bus 1

=> i2c probe 0
Valid chip addresses: 50 18

=> i2c probe 1
Valid chip addresses: 50 18 68
```

### 3. Read Encrypted Flag (Bus 1)
```bash
=> i2c bus 1
=> i2c olen 0x50 2
=> i2c read 0x50 0x800 64
# Output includes:
# encrypted_flag=ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928
```

### 4. Read Key/IV (Bus 0)
```bash
=> i2c bus 0
=> i2c olen 0x50 2
=> i2c read 0x50 0x100 64
# Output includes:
# AES_KEY=095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629
# IV=6de582e144380b3b0a62857373c74b44
# AES_MODE=CBC
```

### 5. Decrypt (Python One-Liner)
```bash
python3 -c "
from Crypto.Cipher import AES
key = bytes.fromhex('095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629')
iv = bytes.fromhex('6de582e144380b3b0a62857373c74b44')
ct = bytes.fromhex('ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928')
pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
print(pt[:-pt[-1]].decode())
"
```

### 6. Decrypt (OpenSSL)
```bash
echo "ac4ba6c54c1df8b3852b5c4c0408273cca248dc6d417177624d3b11f63f79928" | xxd -r -p | \
openssl enc -d -aes-256-cbc \
-K 095c845de39347085686d9dd385bebc959316a535ccae8a71f4a3af16dd69629 \
-iv 6de582e144380b3b0a62857373c74b44 \
-nosalt -nopad | \
python3 -c "import sys; d=sys.stdin.buffer.read(); print(d[:-d[-1]].decode())"
```

---

## Key Technical Details

### I2C EEPROM Addressing
- **24C256/512+** EEPROMs use **2-byte (16-bit) addresses**
- U-Boot `i2c olen <addr> <len>` sets address length
- `olen 0x50 2` = 2-byte addressing for device at 0x50
- Without this: reads return garbage (address truncated to 1 byte)

### U-Boot Environment Storage
- `env_offset` variable points to EEPROM offset where environment stored
- Default often 0x800 or 0x1000
- Environment variables include `encrypted_flag`

### I2C Device Map
| Address | Device | Bus | Notes |
|---------|--------|-----|-------|
| 0x50 | EEPROM (24Cxx) | 0, 1 | Primary storage |
| 0x18 | Board ID | 0, 1 | Static manufacturing data |
| 0x68 | RTC (DS3231) | 1 only | Real-time clock |

### AES-256-CBC Decryption
- **Key**: 32 bytes (256 bits) = 64 hex chars
- **IV**: 16 bytes (128 bits) = 32 hex chars
- **Mode**: CBC (Cipher Block Chaining)
- **Padding**: PKCS#7 (strip last byte value)
- **Blocks**: 32-byte ciphertext = 2 AES blocks

### Flag Format
`HTB{33pr0m_d035n7_f0rg37!}` → "eeprom doesn't forget"

---

## Dependencies
```bash
python3 -m venv venv
./venv/bin/pip install pycryptodome
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection refused | Start instance from HTB web UI first |
| `i2c read` garbage | Use `i2c olen 0x50 2` for 2-byte addressing |
| Wrong offset | Use `env_offset` from `printenv` |
| Decryption error | Verify IV from same EEPROM read; check PKCS#7 |
| `AES_KEY` not found | Read from Bus 0 @ 0x100 (not Bus 1) |

## Flag
`HTB{33pr0m_d035n7_f0rg37!}`

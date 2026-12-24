# HTB Flagportation :  Proof of Concept

## Working Exploit (`solve.py`)
```python
#!/usr/bin/env python3
"""
HTB Flagportation :  Quantum Teleportation Solver

Usage: python3 solve.py [host] [port]
Default: 154.57.164.64:32141
"""
from pwn import *
import re
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "154.57.164.64"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 32141

context.log_level = "error"

io = remote(HOST, PORT)

bits_str = b""

for i in range(204):
    io.recvuntil(b"Qubit ")
    qnum_str = io.recvuntil(b"/204").decode().replace("/204", "").strip()
    io.recvuntil(b"Basis : ")
    basis = io.recv(1)
    io.recvuntil(b"Measurement of qubit 0 : ")
    q0 = io.recv(1)
    io.recvuntil(b"Measurement of qubit 1 : ")
    q1 = io.recv(1)
    io.recvuntil(b"Specify the instructions :")
    
    # Pauli corrections on qubit 2 :  NO trailing semicolon!
    instructions = ""
    if q1 == b"1":
        instructions += "X:2;"
    if q0 == b"1":
        instructions += "Z:2;"
    if not instructions:
        instructions = "X:0"  # dummy on already-measured qubit
    else:
        instructions = instructions.rstrip(";")  # critical: remove trailing semicolon
    
    io.sendline(instructions.encode())
    
    io.recvuntil(b"Specify the measurement basis :")
    io.sendline(basis)
    
    io.recvuntil(b"Measurement of qubit 2 : ")
    q2 = io.recv(1)
    
    # Decode 2-bit chunk
    if basis == b"Z":
        bits = b"00" if q2 == b"0" else b"01"
    else:
        bits = b"10" if q2 == b"0" else b"11"
    
    bits_str += bits
    
    if (i + 1) % 20 == 0:
        partial = bits_str.decode('ascii')
        byte_str = ""
        for j in range(0, len(partial)-7, 8):
            byte_str += chr(int(partial[j:j+8], 2))
        print(f"[*] {i+1}/204: {byte_str[:40]}...")

# Final decode
binary_string = bits_str.decode('ascii')
bytes_list = [binary_string[i:i+8] for i in range(0, len(binary_string), 8)]
chars = [chr(int(byte, 2)) for byte in bytes_list]
result_string = ''.join(chars)

print(f"\n[+] Decoded ({len(binary_string)} bits):")
print(f"    {result_string}")

if "HTB{" in result_string:
    start = result_string.index("HTB{")
    end = result_string.index("}", start) + 1
    print(f"\n[+] FLAG: {result_string[start:end]}")

io.close()
```

### Usage
```bash
python3 solve.py
# or
python3 solve.py 154.57.164.64 32141
```

### Output
```
[*] 20/204: HTB{c...
[*] 40/204: HTB{c0mpL3...
...
[+] Decoded (408 bits):
    HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}

[+] FLAG: HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}
```

---

## Manual Exploit with netcat

### Step 1: Connect
```bash
nc 154.57.164.64 32141
```

### Step 2: Play the Game
For each round, when prompted:
```
Specify the instructions : 
```
Send corrections based on the measurements:
- If "Measurement of qubit 1 : 1" → send `X:2`
- If "Measurement of qubit 0 : 1" → send `Z:2`
- If both → send `X:2;Z:2`
- If neither → send `X:0` (dummy)

Then:
```
Specify the measurement basis : 
```
Send `Z` or `X` (same as announced).

Read `Measurement of qubit 2 : 0|1` and decode.

### Example Round
```
Qubit 1/204
Basis : Z
Measurement of qubit 0 : 1
Measurement of qubit 1 : 0
Specify the instructions : Z:2
Specify the measurement basis : Z
Measurement of qubit 2 : 1
```
→ m0=1, m1=0 → apply Z:2 → measured 1 in Z basis → bits = "01"

---

## Verification Checklist

- [ ] Connect to QTT terminal via TCP
- [ ] Read round info (Qubit N/204, Basis, measurements)
- [ ] Send corrections on qubit 2 (X:2, Z:2, or both)
- [ ] NO trailing semicolon in instructions
- [ ] Send measurement basis
- [ ] Read measurement of qubit 2
- [ ] Decode 2 bits per round
- [ ] After 204 rounds: decode bits → bytes → ASCII
- [ ] Extract flag

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Invalid instruction" + connection close | Remove trailing semicolon from instructions |
| Connection closes after 4-5 rounds | Check for trailing semicolon on dummy instruction |
| Garbled output | Verify decode table (Z→00/01, X→10/11) |
| Wrong bits | Ensure corrections are on qubit 2, not qubit 1 |
| EOFError | Server may have rejected input; check instruction format |

---

## Dependencies
```bash
pip install pwntools
```

---

## Flag
`HTB{c0mpL371ng_7h3_qu4n7um_73L3p0r74710n_pr070c0L!}`

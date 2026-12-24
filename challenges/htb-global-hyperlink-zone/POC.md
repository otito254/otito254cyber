# HTB Global Hyperlink Zone :  Proof of Concept

## Working Exploit

### Complete Exploit (`exploit.py`)
```python
#!/usr/bin/env python3
"""
HTB Global Hyperlink Zone :  Automated Exploit
Sends the quantum circuit solution to the challenge server.

Usage: python3 exploit.py [host] [port]
"""
import socket
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "154.57.164.80"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 44577

# Solution: 5-qubit circuit with Hadamard + CNOT gates
SOLUTION = "H:0;CX:0,1;CX:0,3;H:2;CX:2,4\n"


def exploit():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(15)
    s.connect((HOST, PORT))
    print(f"[*] Connected to {HOST}:{PORT}")

    # Read until prompt
    data = b""
    while b"Specify the instructions" not in data:
        data += s.recv(4096)
    print(f"[+] Got: {data.decode(errors='replace').strip()[:100]}")

    # Send solution
    s.sendall(SOLUTION.encode())
    print(f"[+] Sent: {SOLUTION.strip()}")

    # Read response
    s.settimeout(10)
    response = b""
    try:
        response = s.recv(4096)
    except socket.timeout:
        pass

    text = response.decode(errors='replace')
    print(f"[+] Response: {text}")

    # Extract flag
    if "HTB{" in text:
        start = text.index("HTB{")
        end = text.index("}", start) + 1
        flag = text[start:end]
        print(f"\n[+] FLAG: {flag}")
        return flag
    else:
        print("[-] No flag found in response")
        return None


if __name__ == "__main__":
    flag = exploit()
    if flag:
        print(f"\n[+] Successfully captured: {flag}")
```

### Usage
```bash
python3 exploit.py
# or specify host/port
python3 exploit.py 154.57.164.80 44577
```

### Output
```
[*] Connected to 154.57.164.80:44577
[+] Got: Welcome to the Global Hyperlink Zone! ... Specify the instructions :
[+] Sent: H:0;CX:0,1;CX:0,3;H:2;CX:2,4
[+] Response: Hyperlink initialized successfully! Connection ID: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!} Specify the instructions :

[+] FLAG: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}

[+] Successfully captured: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}
```

---

## Manual Exploit with netcat

### Step 1: Connect
```bash
nc 154.57.164.80 44577
```

### Step 2: Send the Solution
When prompted with `Specify the instructions :`, type:
```
H:0;CX:0,1;CX:0,3;H:2;CX:2,4
```

### Step 3: Receive the Flag
```
Hyperlink initialized successfully! Connection ID: HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}
Specify the instructions :
```

---

## Solution Explanation

### The Quantum Circuit
```
Qubit 0: ──H──●──────────
Qubit 1: ─────X──────────
Qubit 2: ─────────H──●──
Qubit 3: ───────────X──
Qubit 4: ────────────X──
```

### Gate Sequence Breakdown

| # | Gate | Parameters | Meaning |
|---|------|-----------|---------|
| 1 | `H` | target=0 | Hadamard on qubit 0 :  superposition |
| 2 | `CX` | control=0, target=1 | CNOT :  copy qubit 0 to qubit 1 |
| 3 | `CX` | control=0, target=3 | CNOT :  copy qubit 0 to qubit 3 |
| 4 | `H` | target=2 | Hadamard on qubit 2 :  independent superposition |
| 5 | `CX` | control=2, target=4 | CNOT :  copy qubit 2 to qubit 4 |

### Why It Works
- **Group A (0,1,3)**: All three qubits are entangled via qubit 0's superposition → identical measurements
- **Group B (2,4)**: Both entangled via qubit 2's superposition → identical measurements  
- **Groups differ**: Independent Hadamard sources → different random sequences
- **No trivial states**: Hadamard gates prevent all-0/all-1 outcomes

---

## Verification Checklist

- [ ] Connect to target via TCP socket
- [ ] Wait for "Specify the instructions :" prompt
- [ ] Send the gate sequence with newline
- [ ] Receive "Hyperlink initialized successfully!"
- [ ] Extract flag from response

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No response | Check host/port; ensure TCP connectivity |
| Wrong format | Use `H:<n>` or `CX:<n>,<n>` separated by semicolons |
| All-0/all-1 rejected | Ensure H gates are included (creates superposition) |
| Connection refused | Challenge instance may have expired :  restart from HTB web UI |

---

## Flag
`HTB{4_57r4ng3_gr33nb3rg3r_h0rn3_z31L1ng3r_57473_1n1714L1z35_7h3_hyp3rL1nk!}`

---

## Dependencies
```bash
# Standard library only
python3 exploit.py
```

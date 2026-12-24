# Noisy Vault :  Proof of Concept

## Summary
Solving script for the HTB "Noisy Vault" quantum challenge. Recovers the 64-bit vault access
code from a single noisy quantum oracle measurement and submits it to unlock the flag.

## Target
- Host: `154.57.164.71:35512`
- Flag: `HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}`

## Working solver (`solve.py`)

```python
#!/usr/bin/env python3
import socket, time, json, re

HOST = "154.57.164.71"
PORT = 35512
# 16 data->ancilla CNOTs across 4 ancillas (validation: >=16 links, >=4 active ancillas)
CIRCUIT = ";".join(f"CX:{i},{64+i%4}" for i in range(16))
TOTAL_DATA = 64

class Conn:
    def __init__(self, h, p):
        self.s = socket.create_connection((h, p), timeout=30)
        self.s.settimeout(30); self.buf = b""
    def _fill(self):
        try: ch = self.s.recv(65536)
        except socket.timeout: return b""
        if not ch: return b""
        self.buf += ch; return ch
    def read_until(self, needle, timeout=30):
        self.s.settimeout(timeout); dep = time.time()+timeout
        while needle not in self.buf:
            if time.time() > dep: raise TimeoutError(needle)
            self._fill()
        i = self.buf.index(needle)
        out = self.buf[:i]; self.buf = self.buf[i+len(needle):]; return out
    def read_line(self, timeout=30):
        self.s.settimeout(timeout)
        while b"\n" not in self.buf:
            if not self._fill(): break
        i = self.buf.find(b"\n")
        if i < 0: out, self.buf = self.buf, b""
        else: out, self.buf = self.buf[:i], self.buf[i+1:]
        return out
    def send(self, data):
        if not data.endswith(b"\n"): data += b"\n"
        self.s.sendall(data)
    def drain(self, timeout=8):
        self.s.settimeout(timeout); out = b""
        try:
            while True:
                ch = self.s.recv(65536)
                if not ch: break
                out += ch
        except socket.timeout: pass
        return out

def majority_key(counts):
    sums = [0]*TOTAL_DATA; total = 0
    for bs, freq in counts.items():
        total += freq
        for i in range(TOTAL_DATA):
            if bs[-(i+1)] == "1":   # Qiskit ordering: rightmost char = qubit 0
                sums[i] += freq
    return "".join("1" if sums[i] > total/2 else "0" for i in range(TOTAL_DATA))

c = Conn(HOST, PORT)
c.read_until(b"Choice > ")          # banner/menu
c.send(b"1")                         # 1. Access Quantum Oracle
c.read_until(b"> ")
c.send(CIRCUIT.encode())             # submit corrective circuit
c.read_until(b"[Oracle] Results: ")
line = c.read_line().decode().strip()
m = re.search(r"\{.*\}", line)
if not m:
    line += c.drain(5).decode(); m = re.search(r"\{.*\}", line)
counts = json.loads(m.group(0))
key = majority_key(counts)
print(f"[+] Recovered key: {key}")
c.read_until(b"Choice > ")
c.send(b"2")                         # 2. Enter Vault Access Code
c.read_until(b"access code:")
c.send(key.encode())
print(c.drain(10).decode())
c.s.close()
```

## Execution result
```
$ qenv/bin/python solve.py
[+] Got 4096 shots, 2665 distinct outcomes
[+] Recovered key: 0101100110101001110111100001011111111110110000101000000001000011
> 
[+] Access Granted! The vault opens: HTB{Qu4nTUm_n01s3_c4nt_st0p_th3_v4ult_h4ck!}
```

## Why it works
- The vault prepares each data qubit `i` in `|secret_key[i]>` via an `X` gate.
- A CNOT with a data qubit as **control** leaves the data qubit's computational-basis value unchanged, so measuring the data qubits still reveals the key (control is untouched by an ideal CNOT).
- CNOTs to ancilla qubits satisfy the oracle's structural-activity validation (`data_ancilla_links >= 16`, `active_ancillas >= 4`) without corrupting the data readout.
- The noise model (~1% measurement, ~2% two-qubit, ~1.4% single-qubit depolarizing + amplitude damping, plus 6 idle `id` cycles) flips only a small fraction of shots per bit. With 4096 shots, per-bit majority vote recovers the key with overwhelming probability (verified 5/5 locally with random keys before connecting).
- Only **one** oracle call and **one** unlock attempt are needed :  both succeeded on the live service.

## Files
- `solve.py` :  live solver used against `154.57.164.71:35512` (this POC)
- `WRITEUP.md` :  technical deep-dive
- `RUNBOOK.md` :  operational procedure
- `EXECUTIVE_REPORT.md` :  management summary

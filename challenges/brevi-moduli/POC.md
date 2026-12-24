# Brevi Moduli :  Proof of Concept

**Challenge:** Brevi Moduli  
**Target:** 154.57.164.76:36420  

---

## 1. Purpose

This PoC demonstrates the complete solving pipeline for the Brevi Moduli challenge:
1. Connect to the server
2. Extract the RSA modulus from the PEM public key
3. Factor the 220-bit modulus using parallel Montgomery ECM
4. Submit both prime factors
5. Repeat for 5 rounds
6. Collect the flag

## 2. Solver Script (`solve_parallel.py`)

```python
#!/usr/bin/env python3
"""
brevi moduli solver - parallel C ECM version.
Runs 4 parallel ECM processes for faster factoring.
"""
import socket
import re
import subprocess
import threading
from Crypto.PublicKey import RSA

HOST = '154.57.164.76'
PORT = 36420
ECM_BIN = '/path/to/ecm_factor'

result_holder = {'factor': None, 'cofactor': None}
result_lock = threading.Lock()


def run_ecm(n, b1, curves, seed_offset):
    try:
        result = subprocess.run(
            [ECM_BIN, str(n), str(b1), str(curves), str(seed_offset)],
            capture_output=True, text=True, timeout=600
        )
        match = re.search(r'Factor:\s*(\d+)', result.stdout)
        if match:
            p = int(match.group(1))
            q = n // p
            if p * q == n:
                with result_lock:
                    if result_holder['factor'] is None:
                        result_holder['factor'] = p
                        result_holder['cofactor'] = q
    except subprocess.TimeoutExpired:
        pass


def factor_with_parallel_ecm(n, b1=250000, curves_per_proc=500, num_procs=4):
    result_holder['factor'] = None
    result_holder['cofactor'] = None

    threads = []
    for i in range(num_procs):
        t = threading.Thread(
            target=run_ecm,
            args=(n, b1, curves_per_proc, i * curves_per_proc)
        )
        t.start()
        threads.append(t)

    for t in threads:
        t.join(timeout=600)

    if result_holder['factor']:
        return sorted([result_holder['factor'], result_holder['cofactor']])
    return None


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(None)
    s.connect((HOST, PORT))
    s.settimeout(10)

    buf = ''

    for round_num in range(1, 6):
        # Read until public key PEM
        while 'BEGIN PUBLIC KEY' not in buf:
            chunk = s.recv(4096).decode(errors='replace')
            if not chunk:
                return
            buf += chunk

        pem_match = re.search(
            r'-----BEGIN PUBLIC KEY-----\n(.*?)\n-----END PUBLIC KEY-----',
            buf, re.DOTALL
        )
        pem_b64 = pem_match.group(1).replace('\n', '')
        key = RSA.import_key(
            f'-----BEGIN PUBLIC KEY-----\n{pem_b64}\n-----END PUBLIC KEY-----'
        )
        n = key.n

        # Remove processed data from buffer
        end_idx = buf.find('-----END PUBLIC KEY-----') + len('-----END PUBLIC KEY-----')
        buf = buf[end_idx:]

        # Factor n
        factors = factor_with_parallel_ecm(n)
        p, q = factors

        # Submit p
        s.sendall(f"{p}\n".encode())
        buf += s.recv(4096).decode(errors='replace')

        # Submit q
        s.sendall(f"{q}\n".encode())
        buf += s.recv(4096).decode(errors='replace')

    # Collect flag
    flag_data = ''
    while True:
        chunk = s.recv(4096).decode(errors='replace')
        if not chunk:
            break
        flag_data += chunk
        if 'HTB{' in flag_data:
            break

    print(flag_data)
    s.close()


if __name__ == '__main__':
    main()
```

## 3. C ECM (`ecm_factor.c`)

Key features:
- Montgomery curve arithmetic (fast, avoids y-coordinate operations)
- Suyama's parameterization for curve generation
- GMP for arbitrary-precision arithmetic
- Command-line seed parameter for parallel execution
- Outputs `Factor: <number>` when a factor is found

Compile: `gcc -o ecm_factor ecm_factor.c -lgmp -O2`

Usage: `./ecm_factor <n> <B1> <max_curves> <seed_offset>`

## 4. Running the PoC

```bash
# 1. Compile C ECM
gcc -o ecm_factor ecm_factor.c -lgmp -O2

# 2. Run solver
python3 solve_parallel.py
```

Expected output (when server is accessible):
```
=== Round 1/5 ===
n bit length = 220
Factoring n with parallel C ECM...
p = <110-bit prime>
q = <110-bit prime>
Server: Correct!
...
=== Round 5/5 ===
...
*** FLAG: HTB{...} ***
```

## 5. Notes

- ZIP password: `hackthebox`
- Server blocks on `input()` :  no time limit per round
- ECM is probabilistic :  may need multiple attempts with different parameters
- Challenge server must be accessible (may need restart from HTB interface)

# POC :  Rhome (working solver)

A complete, runnable exploit. Save as `solve.py` and run against the live instance. It requires `pycryptodome`.

```python
import socket, hashlib, random, time
from math import isqrt, gcd
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from Crypto.Util.number import long_to_bytes

HOST, PORT = "154.57.164.82", 42400   # <-- update to the live instance host/port

# ---------- primality (Miller-Rabin) ----------
def is_prime(n):
    if n < 2:
        return False
    for p in [2,3,5,7,11,13,17,19,23,29,31,37]:
        if n % p == 0:
            return n == p
    d = n - 1; s = 0
    while d % 2 == 0:
        d //= 2; s += 1
    for a in [2,3,5,7,11,13,17,19,23,29,31,37]:
        x = pow(a, d, n)
        if x in (1, n-1):
            continue
        for _ in range(s-1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

# ---------- Pollard rho (factor p-1) ----------
def pollard_rho(n):
    if n % 2 == 0:
        return 2
    while True:
        c = random.randrange(1, n)
        x = random.randrange(0, n); y = x; d = 1
        while d == 1:
            x = (x*x + c) % n
            y = (y*y + c) % n
            y = (y*y + c) % n
            d = gcd(abs(x-y), n)
        if d != n:
            return d

def factor(n):
    res = []
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            res.append(m); continue
        d = pollard_rho(m)
        stack.append(d); stack.append(m // d)
    return res

# ---------- socket helpers ----------
class Conn:
    def __init__(self, host, port):
        self.s = socket.create_connection((host, port), timeout=30)
        self.s.settimeout(30)
        self.buf = b""
    def recv_some(self):
        chunk = self.s.recv(65536)
        if not chunk:
            raise EOFError("connection closed")
        self.buf += chunk
        return chunk
    def read_line(self):
        while b"\n" not in self.buf:
            self.recv_some()
        idx = self.buf.index(b"\n")
        out = self.buf[:idx]
        self.buf = self.buf[idx + 1:]
        return out
    def send_line(self, line):
        self.s.sendall(line + b"\n")

# ---------- baby-step giant-step ----------
def bsgs(g, A, p, q):
    m = isqrt(q) + 1
    table = {}
    e = 1
    for j in range(m):
        table[e] = j
        e = e * g % p
    ginv = pow(g, p - 2, p)
    ginvm = pow(ginv, m, p)
    gamma = A
    for i in range(m):
        if gamma in table:
            return i * m + table[gamma]
        gamma = gamma * ginvm % p
    return None

def main():
    import re
    c = Conn(HOST, PORT)

    # 1) get parameters
    c.send_line(b"1")
    data = ""
    while "B =" not in data:
        data += c.read_line().decode(errors="replace") + "\n"
    params = {}
    for line in data.splitlines():
        m = re.search(r'(p|g|A|B)\s*=\s*(\d+)', line)
        if m:
            params[m.group(1)] = int(m.group(2))
    p, g, A, B = params["p"], params["g"], params["A"], params["B"]

    # 2) factor p-1 = 2*q*r ; q is the 42-bit prime
    q = next(f for f in factor(p - 1) if f.bit_length() == 42)
    assert pow(g, q, p) == 1, "order of g is not q"
    print(f"q = {q} (bits={q.bit_length()}), order(g)==q OK")

    # 3) get ciphertext (same instance!)
    c.send_line(b"3")
    while b"encrypted = " not in c.buf:
        c.recv_some()
    idx = c.buf.index(b"encrypted = ")
    c.buf = c.buf[idx + len(b"encrypted = "):]
    ct_hex = c.read_line().decode(errors="replace").strip()

    # 4) discrete log A = g^a  (BSGS)
    print("running BSGS ...")
    t0 = time.time()
    a = bsgs(g, A, p, q)
    assert pow(g, a, p) == A
    print(f"BSGS done in {time.time()-t0:.1f}s, a = {a}")

    # 5) shared secret + decrypt
    ss = pow(B, a, p)
    key = hashlib.sha256(long_to_bytes(ss)).digest()[:16]
    pt = unpad(AES.new(key, AES.MODE_ECB).decrypt(bytes.fromhex(ct_hex)), 16)
    print("FLAG:", pt.decode(errors="replace"))

if __name__ == "__main__":
    main()
```

## Run
```bash
python3 solve.py
# -> FLAG: HTB{945dc7a40d80072c42dd8657e210ef81}
```

## Notes
- If the connection is refused, the instance has restarted/reassigned :  update `HOST,PORT` and re-run.
- Do not choose menu option `2` between getting params and getting the ciphertext, or the key will differ from the ciphertext.

# ShinyHunter :  POC (Proof of Concept / Working Solver)

**Target:** `154.57.164.68:33763`
**Flag:** `HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}`

Working files live in `/home/scop/.hermes/cache/scratch/htb-shinyhunter/`:
`sim.py` (RNG replica) and `solve.py` (live solver). Copy them anywhere and run.

## 1. Recon
```bash
cd /home/scop/.hermes/cache/scratch/htb-shinyhunter
# source extracted from the challenge zip (pw: hackthebox):
#   shiny_zip/challenge/chall.py
python3 -c "import sim; print('sim ok')"
```

## 2. `sim.py` :  offline RNG replica (validated against `chall.py`)
```python
import random

A = 1664525
C = 1013904223
M = 2 ** 32

def lcg(seed):
    return (A * seed + C) % M

def generate_ids(seed):
    random.seed(seed)
    tid = random.randint(0, 65535)
    sid = random.randint(0, 65535)
    return tid, sid

NATURES = ["Adamant","Bashful","Bold","Brave","Calm","Careful","Docile","Gentle",
           "Hardy","Hasty","Impish","Jolly","Lax","Lonely","Mild","Modest","Naive",
           "Naughty","Quiet","Quirky","Rash","Relaxed","Sassy","Serious","Timid"]

def starter_shiny(seed, tid, sid, i):
    random.seed(seed + i)
    for _ in range(6):
        random.randint(20, 31)
    random.choice(NATURES)
    pid = random.randint(0, 2 ** 32 - 1)
    shiny_value = ((tid ^ sid) ^ (pid & 0xFFFF) ^ (pid >> 16))
    return shiny_value < 8

def good_times(mac_int, tmin=18, tmax=200000):
    out = []
    for t in range(tmin, tmax + 1):
        seed = lcg(t + mac_int)
        tid, sid = generate_ids(seed)
        idxs = [i for i in range(3) if starter_shiny(seed, tid, sid, i)]
        if idxs:
            out.append((t, idxs))
    return out
```

## 3. `solve.py` :  live solver (final, solves on attempt 1)
```python
#!/usr/bin/env python3
import socket, sys, time, re, select

HOST, PORT = "154.57.164.68", 33763
THRESHOLD = 360  # skip MACs whose smallest good t exceeds this (reconnect instead)
sys.path.insert(0, "/home/scop/.hermes/cache/scratch/htb-shinyhunter")
import sim

class Conn:
    def __init__(self, host, port):
        t0 = time.time()
        self.s = socket.create_connection((host, port), timeout=30)
        self.rtt = time.time() - t0              # connect handshake ~= D
        self.s.settimeout(30)
        self.buf = b""
        self.T_logo = None
        self.MAC = None

    def recv(self):
        data = self.s.recv(4096)
        if not data:
            raise EOFError("connection closed")
        if self.T_logo is None:
            self.T_logo = time.time()
        self.buf += data
        return data

    def wait(self, pat, timeout=60):
        if isinstance(pat, str):
            pat = pat.encode()
        p = re.compile(pat, re.S)
        deadline = time.time() + timeout
        while True:
            m = p.search(self.buf)
            if m:
                return m
            rem = deadline - time.time()
            if rem <= 0:
                raise TimeoutError(pat.pattern)
            r, _, _ = select.select([self.s], [], [], min(rem, 5))
            if r:
                self.recv()

    def send(self, data):
        self.s.sendall(data.encode() if isinstance(data, str) else data)

def shiny_indices(mac_int, t):
    seed = sim.lcg(t + mac_int)
    tid, sid = sim.generate_ids(seed)
    return [i for i in range(3) if sim.starter_shiny(seed, tid, sid, i)]

def attempt():
    c = Conn(HOST, PORT)
    print(f"[+] Connected (RTT={c.rtt:.3f}s)")

    c.wait(rb"Mac Address:\s*([0-9a-fA-F:]{17})")
    c.MAC = re.search(rb"([0-9a-fA-F:]{17})", c.buf.split(b"Mac Address:")[-1]).group(1).decode()
    mac_int = int(c.MAC.replace(":", ""), 16)
    print(f"[+] Logo T_logo={c.T_logo:.3f} MAC={c.MAC} int={mac_int} RTT={c.rtt:.3f}")

    good = sim.good_times(mac_int, 25, 100000)
    if not good or good[0][0] > THRESHOLD:
        print(f"[-] Smallest good t={good[0][0] if good else 'none'} > {THRESHOLD}; reconnecting")
        c.s.close()
        return None
    t_target, idxs = good[0]
    print(f"[+] Target formatted_time t={t_target} -> shiny idxs {idxs}")

    # +2: boot_time is set ~2s after the logo (logo dialog sleeps 2s first)
    T_send = c.T_logo + t_target + 2 + 0.5 - c.rtt
    c.wait(rb"Enter your name:\s*$")
    now = time.time()
    if T_send > now:
        time.sleep(T_send - now)
    c.send("solving\n")
    print(f"[+] Name sent at T_send (target diff={T_send - c.T_logo:.3f}s)")

    c.wait(rb"1\.\s*Bulbasaurus")
    T_starters = time.time()
    raw = T_starters - c.T_logo - 10.0
    actual_t = int(raw)
    # boot_time is ~2s after the logo, so actual_t = formatted_time + 2
    formatted_time = actual_t - 2
    print(f"[+] Starters -> actual_t={actual_t} -> formatted_time={formatted_time} (raw={raw:.4f})")

    sidxs = shiny_indices(mac_int, formatted_time)
    if not sidxs:
        print(f"[-] No shiny starter at formatted_time={formatted_time}; reconnecting")
        c.s.close()
        return None
    chosen_idx = sidxs[0]
    print(f"[+] Shiny starter index={chosen_idx} at formatted_time={formatted_time}")

    c.send(f"{chosen_idx + 1}\n")
    print(f"[+] Chose starter {chosen_idx + 1}")

    # read until close (server may close right after the flag), then scan buffer
    deadline = time.time() + 30
    try:
        while time.time() < deadline:
            r, _, _ = select.select([c.s], [], [], 1)
            if r:
                data = c.s.recv(4096)
                if not data:
                    break
                c.buf += data
    except Exception:
        pass
    m = re.search(rb"HTB\{[^}]+\}", c.buf)
    if m:
        flag = m.group(0).decode()
        print(f"[!] FLAG: {flag}")
        return flag
    else:
        print(f"[-] No flag in buffer. Tail: {c.buf[-300:]!r}")
        c.s.close()
        return None

def main():
    for attempt_no in range(1, 12):
        print(f"\n=== Attempt {attempt_no} ===")
        try:
            flag = attempt()
        except Exception as e:
            print(f"[!] Attempt {attempt_no} crashed: {e!r}; reconnecting")
            flag = None
        if flag:
            print(f"\n[!] SOLVED on attempt {attempt_no}: {flag}")
            return
        time.sleep(1)
    print("[-] Not solved after 11 attempts")

if __name__ == "__main__":
    main()
```

## 4. Run
```bash
cd /home/scop/.hermes/cache/scratch/htb-shinyhunter
python3 solve.py
```

Observed successful run (attempt 1):
```
[+] Connected (RTT=0.234s)
[+] Logo T_logo=... MAC=09:91:6d:e9:ca:e7 int=... RTT=0.234
[+] Target formatted_time t=220 -> shiny idxs [2]
[+] Name sent at T_send (target diff=222.266s)
[+] Starters ... -> actual_t=222 -> formatted_time=220 (raw=222.5293)
[+] Shiny starter index=2 at formatted_time=220
[+] Chose starter 3
[!] FLAG: HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}
[!] SOLVED on attempt 1: HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}
```

## 5. Why it works / gotchas
- `formatted_time` = seconds since boot (`battery_died` zeroes system time), so
  you steer the RNG seed by *when* you submit the name.
- The logo is printed ~2s **before** `boot_time` (line 148 vs line 146 `sleep(2)`),
  hence the mandatory `+2` on both the send target and the back-computed
  `formatted_time`.
- The 10s gap (five 2s dialogs) between name-entry and the starter list cancels
  in the timestamp measurement; the outbound/return network delays also cancel,
  so `T_starters - T_logo - 10 - 2` recovers the server's `formatted_time` exactly.
- If the computed second has no shiny starter (or a network spike shifted it),
  reconnect for a fresh MAC. The wait threshold keeps attempts bounded.

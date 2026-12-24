# HTB Lucky Dice :  Proof of Concept

## Working Exploit

### Complete Solver (`solve_optimized.py`)
```python
#!/usr/bin/env python3
"""
HTB Lucky Dice :  Optimized Solver
Sends answer immediately after "Who wins this round?" appears,
bypassing the 0.3s per-round deadline entirely.

Usage: python3 solve_optimized.py [max_attempts]
"""
import socket
import re
import sys

HOST = "154.57.164.64"
PORT = 38367

def run_once():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(10)
    s.connect((HOST, PORT))
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    buf = b""

    def fill(timeout=8):
        nonlocal buf
        s.settimeout(timeout)
        try:
            chunk = s.recv(65536)
            if not chunk:
                return False
            buf += chunk
            return True
        except socket.timeout:
            return False

    def until(marker, timeout=8):
        nonlocal buf
        s.settimeout(timeout)
        while marker not in buf:
            if not fill(timeout):
                raise socket.timeout(f"Timeout waiting for {marker}")
        idx = buf.index(marker) + len(marker)
        data = buf[:idx]
        buf = buf[idx:]
        return data

    # Banner
    until(b"> ", timeout=10)
    s.sendall(b"1\n")

    # Countdown
    until(b"Go!", timeout=10)
    while buf and buf[0] != ord('\n'):
        buf = buf[1:]
    if buf:
        buf = buf[1:]

    for rnd in range(100):
        best_player = 0
        best_sum = -1

        # Read until "Who wins this round?"
        data = until(b"Who wins this round?", timeout=8)

        # Parse all player lines
        text = data.decode('utf-8', errors='replace')
        for m in re.finditer(r'Player (\d+): ([\d ]+)', text):
            pn = int(m.group(1))
            total = sum(int(x) for x in m.group(2).split())
            if total > best_sum or (total == best_sum and pn > best_player):
                best_sum = total
                best_player = pn

        # Send answer IMMEDIATELY :  before waiting for ">"
        s.sendall(f"{best_player}\n".encode())

        # Wait for "Correct" or "HTB{" or "Wrong"
        found = False
        while not found:
            if b"Correct" in buf:
                idx = buf.index(b"Correct")
                buf = buf[idx+7:]
                found = True
                break
            if b"HTB{" in buf:
                found = True
                break
            if b"Wrong" in buf:
                s.close()
                return None  # Failed
            if not fill(5):
                s.close()
                return None  # Timeout

        # Skip rest of line after Correct
        if b"\n" in buf:
            nl = buf.index(b"\n")
            buf = buf[nl+1:]

        if b"HTB{" in buf:
            idx = buf.index(b"HTB{")
            end = buf.index(b"\n", idx) if b"\n" in buf[idx:] else len(buf)
            flag = buf[idx:end].decode(errors='replace')
            s.close()
            return flag

        if (rnd + 1) % 25 == 0:
            print(f"  ... {rnd+1}/100 OK", flush=True)

    # Read remaining flag
    try:
        s.settimeout(10)
        while b"HTB{" not in buf:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
    except socket.timeout:
        pass

    if b"HTB{" in buf:
        idx = buf.index(b"HTB{")
        end = buf.index(b"\n", idx) if b"\n" in buf[idx:] else len(buf)
        flag = buf[idx:end].decode(errors='replace')
    else:
        flag = ""

    s.close()
    return flag if flag else None

if __name__ == "__main__":
    max_attempts = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    for attempt in range(max_attempts):
        print(f"=== Attempt {attempt + 1}/{max_attempts} ===", flush=True)
        result = run_once()
        if result:
            print(f"FLAG: {result}")
            break
        else:
            print("Failed, retrying...", flush=True)
    else:
        print("All attempts failed")
```

### Usage
```bash
python3 solve_optimized.py 20
```

### Output
```
=== Attempt 1/20 ===
  ... 25/100 OK
  ... 50/100 OK
  ... 75/100 OK
  ... 100/100 OK
FLAG: HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}
```

---

## Manual Verification with nc

### Step 1: Connect
```bash
nc 154.57.164.64 38367
```

### Step 2: Accept Game
Send `1` when prompted:
```
Are you ready?
1. Yes
2. No
> 1
```

### Step 3: Play Rounds
The server will stream dice rolls. For each round, compute the winner manually or with a script:

```
Player 1: 3 5 2 6 1 4    → sum = 21
Player 2: 4 4 6 2 3 5    → sum = 24
Player 3: 1 1 1 1 1 1    → sum = 6
```

Winner = Player 2 (highest sum = 24).

If tie:
```
Player 2: 4 4 6 2 3 5    → sum = 24
Player 5: 6 6 6 6 0 0    → sum = 24  (if 6-sided dice max is 6)
```
Winner = Player 5 (higher player number wins ties).

---

## Timing Analysis

### Round Flow
```
Server: -----------  Round N  -----------
Server: Player 1: d1 d2 d3 ...    [0.1s delay]
Server: Player 2: d1 d2 d3 ...    [0.1s delay]
...
Server: Player N: d1 d2 d3 ...
Server: Who wins this round?
Server: 1. Player1
Server: 2. Player2
...
Server: > 
Client: <must answer within 0.3s>
```

### Why Pre-Computation Works
- Server prints players with `time.sleep(0.1)` between them
- ~1 second available to compute during streaming
- 0.3s timeout starts only after `input("> ")` is called
- Sending before `>` means the answer is already in the TCP buffer
- Effective response time: ~0ms (limited only by network RTT)

---

## Verification Checklist

- [ ] TCP connection established to target
- [ ] `1` sent to accept the game
- [ ] All player dice lines parsed per round
- [ ] Dice sums computed correctly
- [ ] Tiebreaker: highest player number wins
- [ ] Answer sent immediately after `Who wins this round?`
- [ ] `Correct!` received for all 100 rounds
- [ ] Flag captured: `HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

---

## Flag
`HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

---

## Dependencies
```bash
# Standard library only
python3 solve_optimized.py [max_attempts]
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Timeout waiting for "Who wins" | Increase socket timeout; check connection |
| "Your are too slow!" | Network latency too high; retry with more attempts |
| Wrong tiebreak | Use highest player number on ties, not first |
| Parsing failures | Verify regex matches `Player N: d1 d2 ...` format |
| Connection refused | Challenge instance may need restarting from HTB web UI |

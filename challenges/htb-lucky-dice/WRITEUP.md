# HTB Lucky Dice :  Writeup

## Challenge Information
- **Name**: Lucky Dice
- **Platform**: HackTheBox
- **Category**: Misc / Automation
- **Difficulty**: Very Easy
- **Target**: `154.57.164.64:38367` (TCP)

## Description
How fast can you keep score?

A speed-based dice game where you must compute the round winner (highest dice sum) for 100 rounds with only 0.3 seconds to answer each round.

## Solution Overview

### The Game
1. Server welcomes you and asks if you're ready
2. Send `1` (Yes) to start
3. 100 rounds are played
4. Each round:
   - N players (random 8–13) each roll (round × 2 + 2) dice
   - Server prints each player's dice with 0.1s delay between players
   - Server asks "Who wins this round?"
   - Player must answer within 0.3 seconds
5. Winner = highest dice sum; ties broken by highest player number

### Key Insight: Timing Bypass
The 0.3s timeout starts **after** `input("> ")` is called, not when the question is asked. The server prints player lines with `time.sleep(0.1)` between them, giving ~1 second per round to pre-compute the winner.

By sending the answer immediately after `Who wins this round?` appears (before the `>` prompt), the answer sits in the TCP buffer and is read instantly when `input()` executes :  making the effective response time ~0ms.

### Tiebreaker Rule
Python's `sorted(dice_sum.items(), key=lambda x: x[1])[-1]` performs a stable sort. With ties, the last element in dict order wins :  which is the highest-numbered player.

```python
max_sum = max(players.values())
winner = max(p for p, s in players.items() if s == max_sum)
```

## Step-by-Step Solution

### Step 1: Connect and Accept
```python
s = socket.create_connection((HOST, PORT))
s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

# Read banner until ">"
s.recvuntil(b"> ")
s.sendall(b"1\n")

# Read countdown until "Go!"
s.recvuntil(b"Go!")
```

### Step 2: Play Each Round
```python
for rnd in range(100):
    best_player = 0
    best_sum = -1
    
    # Read player lines until "Who wins this round?"
    data = s.recvuntil(b"Who wins this round?")
    
    # Parse all player lines
    for m in re.finditer(r'Player (\d+): ([\d ]+)', data.decode()):
        pn = int(m.group(1))
        total = sum(int(x) for x in m.group(2).split())
        if total > best_sum or (total == best_sum and pn > best_player):
            best_sum = total
            best_player = pn
    
    # Send answer IMMEDIATELY :  before waiting for ">"
    s.sendall(f"{best_player}\n".encode())
    
    # Read "Correct!" response
    ...
```

### Step 3: Capture Flag
After 100 consecutive correct answers, the flag is printed.

## Flag
`HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

## Python Solver

```python
#!/usr/bin/env python3
import socket
import re

HOST = "154.57.164.64"
PORT = 38367

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
s.connect((HOST, PORT))
s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

buf = b""

def fill(timeout=8):
    global buf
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
    global buf
    s.settimeout(timeout)
    while marker not in buf:
        if not fill(timeout):
            raise socket.timeout(f"Timeout waiting for {marker}")
    idx = buf.index(marker) + len(marker)
    data = buf[:idx]
    buf = buf[idx:]
    return data

# Accept game
until(b"> ")
s.sendall(b"1\n")

# Start game
until(b"Go!")
while buf and buf[0] != ord('\n'):
    buf = buf[1:]
if buf:
    buf = buf[1:]

# Play 100 rounds
for rnd in range(100):
    best_player = 0
    best_sum = -1
    
    data = until(b"Who wins this round?")
    text = data.decode('utf-8', errors='replace')
    
    for m in re.finditer(r'Player (\d+): ([\d ]+)', text):
        pn = int(m.group(1))
        total = sum(int(x) for x in m.group(2).split())
        if total > best_sum or (total == best_sum and pn > best_player):
            best_sum = total
            best_player = pn
    
    # Send answer immediately
    s.sendall(f"{best_player}\n".encode())
    
    # Wait for Correct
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
            print("FAILED")
            break
        if not fill(5):
            break

# Get flag
idx = buf.index(b"HTB{")
end = buf.index(b"\n", idx) if b"\n" in buf[idx:] else len(buf)
print(f"FLAG: {buf[idx:end].decode()}")
s.close()
```

## Lessons Learned
1. **Timing model matters**: Client-side timeouts start after `input()`, not when data is sent
2. **Pre-computation beats speed**: ~1 second of data streaming is enough to compute the answer
3. **TCP buffering**: Sending before the prompt means the answer is already buffered when `input()` runs
4. **Tiebreak rules are subtle**: `sorted()[-1]` with stable sort favors the last tied player

## Flag
`HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

# HTB Lucky Dice :  Runbook

## Challenge Overview
- **Platform**: HackTheBox
- **Category**: Misc
- **Difficulty**: Very Easy
- **Target**: `154.57.164.64:38367` (TCP socket)
- **Flag**: `HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

## Prerequisites
- Python 3
- Network access to challenge instance
- Understanding of socket programming and basic timing

## Quick Start
```bash
python3 solve.py [host] [port] [max_attempts]
```

## Solution Steps

### 1. Connect to the Target
```bash
nc 154.57.164.64 38367
```
The server presents a welcome banner and ASCII dice art, then asks if you're ready:
```
Are you ready?
1. Yes
2. No
```

### 2. Accept the Game
Send `1` (Yes) to start.

### 3. Play 100 Rounds
Each round:
1. Server prints round header: `-----------  Round N  -----------`
2. Server streams player dice lines with `time.sleep(0.1)` between each:
   ```
   Player 1: 3 5 2 6 1 4
   Player 2: 4 4 6 2 3 5
   ...
   Player N: ...
   ```
3. Server asks: `Who wins this round?`
4. Server prints numbered options and `> ` prompt
5. Player must answer with the winning player number within 0.3 seconds

### 4. Compute the Winner
For each player, sum their dice values. The winner is:
- Player with the **highest total sum**
- **Tiebreaker**: highest player number (last roller wins)

Python tiebreaker:
```python
max_sum = max(players.values())
winner = max(p for p, s in players.items() if s == max_sum)
```

### 5. Key Timing Optimization
The 0.3s timeout starts **after** the server prints `> ` and calls `input()`. The server prints player lines with `time.sleep(0.1)` between them, giving ~1 second per round to pre-compute the winner.

**Critical optimization**: Send the answer immediately after `Who wins this round?` appears, **before** waiting for the `> ` prompt. The answer sits in the TCP buffer and is read instantly when `input()` is called.

### 6. Capture the Flag
After 100 consecutive correct answers, the server prints:
```
Nice job!
Here is your prize:
HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}
```

## Verification Checklist
- [ ] Connect to target via TCP socket
- [ ] Send `1` to accept the game
- [ ] For each round: parse player dice lines, compute sums, determine winner
- [ ] Send winner number immediately after `Who wins this round?`
- [ ] Receive `Correct!` confirmation for all 100 rounds
- [ ] Flag received: `HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

## Common Pitfalls

| Issue | Solution |
|-------|----------|
| Wrong tiebreak rule | Use highest player number on ties, not first |
| Waiting for `>` prompt before sending | Send immediately after `Who wins this round?` |
| Network timeout | Increase socket timeout, retry on failure |
| Parsing errors | Use regex to extract player number and dice values |

## Files
- Solver: `solve_optimized.py`

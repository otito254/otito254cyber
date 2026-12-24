# Executive Report: HTB Lucky Dice Challenge Resolution

## Summary
Successfully solved the **Lucky Dice** misc challenge on Hack The Box, obtaining the flag `HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}` by automating a dice game bot that correctly answered all 100 rounds within the 0.3-second per-round deadline.

## Challenge Context
- **Category**: Misc / Automation / Socket Protocol
- **Difficulty**: Very Easy
- **Target**: TCP service on `154.57.164.64:38367`
- **Platform**: Hack The Box

## Problem Statement
A speed-based dice game where the player must compute the round winner (highest dice sum) for 100 consecutive rounds. Each round has 0.3 seconds to answer. Network latency makes manual play impossible :  automation is required.

## Solution Approach
1. **Connect** to the TCP service and accept the game
2. **For each round**: read all player dice lines as they stream in, sum dice per player, track the highest sum and highest player number (tiebreak)
3. **Send answer immediately** after `Who wins this round?` appears, before the `>` prompt :  the answer sits in the TCP buffer and is read instantly by `input()`
4. **Repeat** for all 100 rounds
5. **Capture the flag** after all rounds pass

## Technical Implementation

### Game Mechanics
| Parameter | Value |
|-----------|-------|
| Total rounds | 100 |
| Players per round | Random 8–13 |
| Dice per player | (round_number × 2 + 2), 6-sided |
| Time limit per round | 0.3 seconds |
| Tiebreaker | Highest player number (last roller) |

### Timing Analysis
- Server prints player lines with `time.sleep(0.1)` between them
- ~1 second available per round for computation
- 0.3s timeout starts **after** `input("> ")` is called
- Sending the answer before `>` bypasses the speed requirement entirely

### Tiebreaker Rule
```python
max_sum = max(players.values())
winner = max(p for p, s in players.items() if s == max_sum)
```
This matches Python's `sorted(dice_sum.items(), key=lambda x: x[1])[-1]` behavior :  stable sort preserves dict order, so the last tied player (highest number) wins.

## Execution Results
```
Attempt 1/20:
  ... 25/100 OK
  ... 50/100 OK
  ... 75/100 OK
  ... 100/100 OK
FLAG: HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}
```

Solved on the first attempt with all 100 rounds correct.

## Security Implications
1. **Timing vulnerabilities**: Client-side timeouts can be bypassed by pre-computing and buffering responses
2. **Input validation**: Server trusts client-submitted winner without re-verifying
3. **Automation**: TCP-based games are easily automated with socket programming

## Key Learnings
1. Always read the source code carefully for tiebreaking logic
2. Client-side timeouts start after `input()`, not after the question is asked
3. Pre-computing during data streaming bypasses tight response deadlines
4. TCP buffering allows sending responses before prompts appear

## Artifacts
- Solver: `solve_optimized.py`
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For similar speed-based challenges, focus on the timing model: when does the clock start, and can you pre-compute before the deadline?

## Flag
`HTB{r0LL1ng-1n-t43_D33P-b0t_n3T-cRe4t10n}`

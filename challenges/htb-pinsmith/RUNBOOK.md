# RUNBOOK :  HTB PINsmith

**Challenge:** PINsmith  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Easy (4.0)  
**Target:** 154.57.164.66:34172  
**Flag:** `HTB{3ff1c13nt_P1n_Cr4cK1nG}`  
**Status:** SOLVED

---

## 1. Objective

Access CygnusCorp's critical system locked behind a numeric PIN. The service exposes an in-browser code editor (Werkzeug 3.1.3) at `http://154.57.164.66:34172/`. A `/run` endpoint accepts source code (`{code, language}`), executes it against hidden test cases, and returns the flag once all cases pass.

The challenge logic:
- Input: a PIN template string, `*` = unknown digit, `0-9` = fixed digit.
- Constraints: known digits stay fixed; no two adjacent digits may be equal; digits may repeat non-adjacently.
- Output: every valid PIN matching the template, one per line, ascending lexicographical order.
- PIN length: 2–10 digits; 1–6 revealed digits.

## 2. Reconnaissance

```bash
nmap -sV -sC -p 34172 154.57.164.66 -Pn
```
- `34172/tcp open http Werkzeug httpd 3.1.3 (Python 3.13.3)`

The homepage (`/`) is a coding IDE:
- Monaco editor, language selector (python/c/cpp/rust).
- "Run Code" → `POST /run` with JSON body `{"code": "...", "language": "python"}`.
- Response: `{"challengeCompleted": true, "flag": "..."}` on success, else a failed test case description.
- `/static/js/prompts.js` contains language templates only (no solution logic).

## 3. Solution Approach

Do not blindly guess PINs against the target. Instead, pre-generate the complete candidate list offline and submit it as a Python program to `/run`.

Algorithm (backtracking DFS):
1. Read the template from stdin.
2. Walk positions left to right.
3. At each `*`, try digits `0`–`9` in ascending order, skipping any digit equal to the previous one.
4. At each fixed digit, reject immediately if it equals the previous digit (no valid completion).
5. When the full length is reached, emit the PIN.
6. DFS pre-order with ascending digit choices yields lexicographic order automatically.

Solver: `pinsmith_solution.py` (see POC.md).

## 4. Execution

Local verification (example from challenge: input `*23`):

```bash
printf '*23' | python3 pinsmith_solution.py
# 023 / 123 / 323 / 423 / ... / 923
```

Submit to the lab:

```bash
CODE=$(python3 -c 'import json; print(json.dumps(open("pinsmith_solution.py").read()))')
curl -s -X POST http://154.57.164.66:34172/run \
  -H 'Content-Type: application/json' \
  -d "{\"code\": $CODE, \"language\": \"python\"}"
```

Expected response:
```json
{"challengeCompleted": true, "flag": "HTB{3ff1c13nt_P1n_Cr4cK1nG}", "result": {}}
```

## 5. Edge Cases Handled

| Template | Result |
|----------|--------|
| `22` | empty output (adjacent fixed digits violate policy) |
| `**` | 90 PINs (10 × 9) |
| `*2*` | 180 PINs, lexicographically sorted |
| `5*3` | fixed endpoints, middle digit ≠ 5 and ≠ 3 |

## 6. Key Takeaways

- The lab is a constrained-combinatorics problem, not a network exploit.
- Generating candidates locally and submitting a solver program minimizes noisy interactions with the target.
- DFS with ascending digit iteration produces lexicographic output without an explicit sort step.

---

*Author: ktito254 :  HTB*  
*Date: 2026-12-21*

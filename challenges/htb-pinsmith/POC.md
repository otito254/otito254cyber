# POC :  HTB PINsmith

**Challenge:** PINsmith  
**Platform:** Hack The Box (Challenges)  
**Target:** 154.57.164.66:34172  
**Flag:** `HTB{3ff1c13nt_P1n_Cr4cK1nG}`  
**Status:** SOLVED  
**Author:** ktito254 :  HTB  
**Date:** 2026-12-21

---

## 1. Proof of Concept

The POC is a Python backtracking solver that, given a PIN template with `*` wildcards, emits every valid PIN (no adjacent equal digits) in ascending lexicographical order. It is submitted to the challenge's `/run` endpoint, which executes it against hidden test cases and returns the flag on full success.

## 2. Solver Source

File: `pinsmith_solution.py` (also at `/home/scop/.hermes/cache/scratch/pinsmith_solution.py`)

```python
import sys


def generate(template):
    n = len(template)
    cur = []
    out = []

    def backtrack(i):
        if i == n:
            out.append(''.join(cur))
            return
        ch = template[i]
        if ch == '*':
            for d in '0123456789':
                if cur and cur[-1] == d:
                    continue
                cur.append(d)
                backtrack(i + 1)
                cur.pop()
        else:
            if cur and cur[-1] == ch:
                return
            cur.append(ch)
            backtrack(i + 1)
            cur.pop()

    backtrack(0)
    return out


def main():
    template = sys.stdin.readline().strip()
    pins = generate(template)
    sys.stdout.write('\n'.join(pins))
    if pins:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
```

## 3. How to Run

**Locally (verify against the challenge example):**

```bash
printf '*23' | python3 pinsmith_solution.py
```

Expected output:
```
023
123
323
423
523
623
723
823
923
```

**Submit to the lab:**

```bash
CODE=$(python3 -c 'import json; print(json.dumps(open("pinsmith_solution.py").read()))')
curl -s -X POST http://154.57.164.66:34172/run \
  -H 'Content-Type: application/json' \
  -d "{\"code\": $CODE, \"language\": \"python\"}"
```

**Expected server response:**

```json
{"challengeCompleted": true, "flag": "HTB{3ff1c13nt_P1n_Cr4cK1nG}", "result": {}}
```

## 4. Example Outputs

| Input | Output (sample / count) | Notes |
|-------|-------------------------|-------|
| `*23` | `023,123,323,...,923` | Matches challenge example exactly |
| `22` | (empty) | Adjacent fixed digits violate policy |
| `**` | 90 PINs | 10 × 9 combinations |
| `5*3` | `503,513,523,543,...` | Middle digit ≠ 5, ≠ 3 |

## 5. Flag

`HTB{3ff1c13nt_P1n_Cr4cK1nG}`

The flag was returned by `POST /run` with `challengeCompleted: true`, confirming all hidden test cases passed.

---

*Author: ktito254 :  HTB*  
*Date: 2026-12-21*

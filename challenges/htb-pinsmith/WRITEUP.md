# WRITEUP :  HTB PINsmith

**Challenge:** PINsmith  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Easy (4.0)  
**Target:** 154.57.164.66:34172  
**Flag:** `HTB{3ff1c13nt_P1n_Cr4cK1nG}`  
**Status:** SOLVED  
**Author:** ktito254 :  HTB  
**Date:** 2026-12-21

---

## 1. Challenge Overview

PINsmith is an in-browser coding challenge hosted on a Werkzeug HTTP server (Python 3.13.3). The scenario: after accessing CygnusCorp's network, a partial PIN for a critical system was recovered. The PIN policy forbids adjacent repeated digits. Unknown positions are `*`. The task is to enumerate every valid PIN matching the template in ascending lexicographical order and have it accepted by the service.

Service behavior:
- `GET /` returns a code editor (Monaco) with language options python/c/cpp/rust.
- "Run Code" sends `POST /run` with `{"code": "...", "language": "..."}`.
- The server runs the code against hidden test cases (template → expected PIN list).
- On full success it returns `{"challengeCompleted": true, "flag": "HTB{...}"}`; otherwise it returns a failing test case with input/output/expected.

There is no authentication on `/run`, and no direct terminal access to guess PINs (per the scenario, direct brute force is rate-limited and risky).

## 2. Reconnaissance

```bash
nmap -sV -sC -p 34172 154.57.164.66 -Pn
```

Result:
```
34172/tcp open http Werkzeug httpd 3.1.3 (Python 3.13.3)
```

The homepage HTML contains:
- Tailwind + Monaco editor UI.
- `/static/js/prompts.js` :  only language boilerplate templates, no challenge logic.
- Frontend JS: `handleRunCode()` POSTs the editor contents to `/run` as JSON.
- A hidden `#success-modal` that renders `data.flag` when `data.challengeCompleted` is true.

## 3. Vulnerability / Logic Analysis

The challenge is a constrained enumeration problem, not a memory-corruption or injection flaw. The "vulnerability" is that the service trusts client-submitted code to produce the answer, and the answer space is small enough to pre-compute fully offline.

Constraints from the description:
- Template length 2–10 digits.
- 1–6 digits revealed (fixed).
- `*` positions can be any digit `0`–`9`.
- No two adjacent digits equal (applies across fixed/unknown boundary too).
- Output sorted ascending lexicographically.

Example (from challenge): input `*23` → `023, 123, 323, 423, ..., 923` (note `223` is excluded because the leading `2` equals the fixed `2`).

## 4. Solution Design

A depth-first backtracking generator:

```
backtrack(position i, current prefix):
    if i == len(template):
        emit prefix
        return
    if template[i] is a digit d:
        if prefix non-empty and prefix[-1] == d: return  # adjacent repeat
        recurse(i+1, prefix + d)
    else:  # template[i] == '*'
        for d in '0'..'9':
            if prefix non-empty and prefix[-1] == d: continue
            recurse(i+1, prefix + d)
```

Because digits are tried in ascending order and recursion is pre-order, the emitted sequence is already lexicographically sorted :  no separate sort step is needed.

Complexity: at most 10 × 9^(n-1) candidates; for n ≤ 10 this is trivially small (worst case ~3.4 billion only if all wildcards, but the revealed-digit constraint and adjacent rule keep real cases far smaller; `**` = 90).

## 5. Implementation

The solver reads one template line from stdin and prints each valid PIN on its own line. Full source is in `POC.md`.

Key properties:
- Fixed digits are echoed verbatim.
- Adjacent equality is checked before recursing, so invalid branches are pruned immediately.
- Output ends with a trailing newline only when at least one PIN exists (empty output for impossible templates like `22`).

## 6. Verification

Locally before submission:

```bash
# Challenge example
printf '*23' | python3 pinsmith_solution.py
# 023 / 123 / 323 / 423 / 523 / 623 / 723 / 823 / 923

# Impossible template (adjacent fixed digits)
printf '22' | python3 pinsmith_solution.py
# (no output)

# All wildcards, length 2 -> 90 candidates
printf '**' | python3 pinsmith_solution.py | wc -l
# 90
```

Submission:

```bash
CODE=$(python3 -c 'import json; print(json.dumps(open("pinsmith_solution.py").read()))')
curl -s -X POST http://154.57.164.66:34172/run \
  -H 'Content-Type: application/json' \
  -d "{\"code\": $CODE, \"language\": \"python\"}"
```

Server response:
```json
{"challengeCompleted": true, "flag": "HTB{3ff1c13nt_P1n_Cr4cK1nG}", "result": {}}
```

`challengeCompleted: true` confirms all hidden test cases passed.

## 7. Flag

`HTB{3ff1c13nt_P1n_Cr4cK1nG}`

---

## 8. Lessons Learned

- Constrained enumeration can be solved completely offline; the target only needs to validate the final answer.
- DFS with ordered candidate iteration naturally produces sorted output, eliminating a post-sort pass.
- Always verify against the challenge's published example before submitting :  it catches off-by-one and ordering bugs immediately.

---

*Author: ktito254 :  HTB*  
*Date: 2026-12-21*

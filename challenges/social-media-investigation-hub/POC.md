# Social Media Investigation Hub :  Proof of Concept

**Challenge:** Social Media Investigation Hub  
**Target:** `154.57.164.67:36461`  
**Flag:** `HTB{alexmorgan_operationsocialstorm2024_february2024}`

---

## 1. Purpose

This PoC demonstrates an automated solver for the Social Media Investigation Hub challenge. It reproduces the full API flow: start the challenge, extract answers from the embedded profile data, submit all nine answers, and retrieve the flag.

## 2. Solver Script

```bash
#!/usr/bin/env bash
# social-media-hub-solver.sh
# Solves HTB "Social Media Investigation Hub" via the challenge API.
set -euo pipefail

TARGET="http://154.57.164.67:36461"
COOKIE_JAR="$(mktemp)"
trap 'rm -f "$COOKIE_JAR"' EXIT

echo "[*] Starting challenge session..."
START_RESP=$(curl -s -c "$COOKIE_JAR" -b "$COOKIE_JAR" -X POST "$TARGET/api/start-challenge" \
  -H 'Content-Type: application/json' -d '{}')

SESSION_ID=$(echo "$START_RESP" | grep -oE '"session_id":"[^"]+"' | cut -d'"' -f4)
if [[ -z "$SESSION_ID" ]]; then
  echo "[!] Failed to start challenge. Response: $START_RESP"
  exit 1
fi
echo "[*] Session ID: $SESSION_ID"

# Answers mapped from embedded profile data (ChirpNet dp, ConnectPro fp, ForumHub pp)
declare -A ANS=(
  [1]="Alex Morgan"
  [2]="RivalTech Inc."
  [3]="operation_social_storm_2024"
  [4]="February 2024"
  [5]="XyloPhone Pro"
  [6]="moderator"
  [7]="University of California, Berkeley"
  [8]="89"
  [9]="1247"
)

echo "[*] Submitting answers..."
for id in $(seq 1 9); do
  RESP=$(curl -s -b "$COOKIE_JAR" -c "$COOKIE_JAR" -X POST "$TARGET/api/submit-answer" \
    -H 'Content-Type: application/json' \
    -d "{\"session_id\":\"$SESSION_ID\",\"question_id\":$id,\"answer\":\"${ANS[$id]}\"}")
  CORRECT=$(echo "$RESP" | grep -o '"correct":\(true\|false\)' | cut -d':' -f2)
  echo "    Q$id: ${ANS[$id]} -> correct=$CORRECT"
done

echo "[*] Retrieving flag..."
FLAG_RESP=$(curl -s -b "$COOKIE_JAR" -c "$COOKIE_JAR" -X POST "$TARGET/api/get-flag" \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SESSION_ID\"}")

FLAG=$(echo "$FLAG_RESP" | grep -oE '"flag":"[^"]+"' | cut -d'"' -f4)
if [[ -n "$FLAG" ]]; then
  echo "[+] FLAG CAPTURED: $FLAG"
else
  echo "[!] Flag not retrieved. Response: $FLAG_RESP"
  exit 1
fi
```

### Usage

```bash
chmod +x social-media-hub-solver.sh
./social-media-hub-solver.sh
```

### Expected Output

```
[*] Starting challenge session...
[*] Session ID: ecc67e1f9cd02740a3cd920bb85793ff9bd2836aac2d9fa678451fcdf6389e1d
[*] Submitting answers...
    Q1: Alex Morgan -> correct=true
    Q2: RivalTech Inc. -> correct=true
    Q3: operation_social_storm_2024 -> correct=true
    Q4: February 2024 -> correct=true
    Q5: XyloPhone Pro -> correct=true
    Q6: moderator -> correct=true
    Q7: University of California, Berkeley -> correct=true
    Q8: 89 -> correct=true
    Q9: 1247 -> correct=true
[*] Retrieving flag...
[+] FLAG CAPTURED: HTB{alexmorgan_operationsocialstorm2024_february2024}
```

## 3. Alternative: Python Solver

A Python equivalent using `requests` with a session:

```python
import requests

TARGET = "http://154.57.164.67:36461"
ANS = {
    1: "Alex Morgan",
    2: "RivalTech Inc.",
    3: "operation_social_storm_2024",
    4: "February 2024",
    5: "XyloPhone Pro",
    6: "moderator",
    7: "University of California, Berkeley",
    8: "89",
    9: "1247",
}

s = requests.Session()
s.headers.update({"Content-Type": "application/json"})

start = s.post(f"{TARGET}/api/start-challenge", json={}).json()
sid = start["session_id"]
print(f"[*] Session: {sid}")

for qid, answer in ANS.items():
    r = s.post(f"{TARGET}/api/submit-answer", json={
        "session_id": sid, "question_id": qid, "answer": answer
    }).json()
    print(f"    Q{qid}: correct={r['correct']}")

flag = s.post(f"{TARGET}/api/get-flag", json={"session_id": sid}).json()
print(f"[+] FLAG: {flag['flag']}")
```

## 4. Verification

- All nine answers submitted returned `"correct":true`.
- `GET /api/get-flag` returned `{"flag":"HTB{alexmorgan_operationsocialstorm2024_february2024}"}`.
- The flag was validated against the challenge submission interface.

## 5. Notes

- The solver relies on the session cookie set by `/api/start-challenge`; the cookie jar must persist across all three API calls.
- Question 7 accepts only the institution name ("University of California, Berkeley"); submitting the full degree string was rejected.
- If a prior incorrect submission poisons session state, restart by calling `/api/start-challenge` again and resubmit all answers.

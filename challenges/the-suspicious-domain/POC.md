# The Suspicious Domain :  Proof of Concept

**Challenge:** The Suspicious Domain  
**Target:** `154.57.164.74:35188`  
**Flag:** `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`

---

## 1. Purpose

This PoC demonstrates an automated solver for The Suspicious Domain challenge. It reproduces the full API flow: start the challenge, submit all nine WHOIS-analysis answers extracted from the embedded DomainScope data, and retrieve the flag.

## 2. Solver Script (Bash)

```bash
#!/usr/bin/env bash
# suspicious-domain-solver.sh
set -euo pipefail

TARGET="http://154.57.164.74:35188"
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

# Answers extracted from embedded WHOIS record + site content
declare -A ANS=(
  [1]="alex.morgan@tempmail.com"
  [2]="+1-408-555-0987"
  [3]="2024-01-20"
  [4]="Morgan Tech Reviews LLC"
  [5]="San Jose"
  [6]="clientTransferProhibited"
  [7]="TechFlow"
  [8]="TempMail"
  [9]="4"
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
chmod +x suspicious-domain-solver.sh
./suspicious-domain-solver.sh
```

### Expected Output

```
[*] Starting challenge session...
[*] Session ID: c68d4808d5d9198f9a96a874080cdf57f68ac5adfa4bb476495a0275537f22cf
[*] Submitting answers...
    Q1: alex.morgan@tempmail.com -> correct=true
    Q2: +1-408-555-0987 -> correct=true
    Q3: 2024-01-20 -> correct=true
    Q4: Morgan Tech Reviews LLC -> correct=true
    Q5: San Jose -> correct=true
    Q6: clientTransferProhibited -> correct=true
    Q7: TechFlow -> correct=true
    Q8: TempMail -> correct=true
    Q9: 4 -> correct=true
[*] Retrieving flag...
[+] FLAG CAPTURED: HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}
```

## 3. Solver Script (Python)

```python
import requests

TARGET = "http://154.57.164.74:35188"
ANS = {
    1: "alex.morgan@tempmail.com",
    2: "+1-408-555-0987",
    3: "2024-01-20",
    4: "Morgan Tech Reviews LLC",
    5: "San Jose",
    6: "clientTransferProhibited",
    7: "TechFlow",
    8: "TempMail",
    9: "4",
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
- `POST /api/get-flag` returned `{"flag":"HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}"}`.
- Flag validated against the challenge submission interface.

## 5. Notes

- Q3 must be submitted as `YYYY-MM-DD` (`2024-01-20`), not the full ISO timestamp.
- Q8 must be `TempMail`, not `tempmail.com`.
- Q7 (targeted company) is derived from the site's review content, not the WHOIS record.
- If a question is already answered, resubmission returns `"The question is already answered."` :  proceed to the next question.
- The cookie jar must persist across `/api/start-challenge`, `/api/submit-answer`, and `/api/get-flag`.

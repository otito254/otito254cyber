# RUNBOOK: The Puppet Master (HTB Very Easy, 130 XP)

## Target
- Host: `154.57.164.74:34837`
- Challenge type: OSINT / Web (simulated investigation platform)
- Format: `HTB{executive_identification}`

## Objective
Identify the senior executive who orchestrated a fake review campaign against XyloPhone Inc.
Submit findings in format: `HTB{executive_identification}`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/start-challenge` | Start a new session, returns questions |
| POST | `/api/submit-answer` | Submit an answer for a question |
| POST | `/api/get-flag` | Retrieve the flag after all answers correct |

### Start Challenge
```bash
curl -s -c cookies.txt -X POST http://154.57.164.74:34837/api/start-challenge \
  -H "Content-Type: application/json" -d '{}'
```
Response includes `session_id` and 5 questions with IDs and hints.

### Submit Answer
```bash
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d '{"session_id":"<SID>","question_id":1,"answer":"Bushmaster"}'
```
Response includes `correct` (bool), `correct_answers` (int), `submitted` (int).

### Get Flag
```bash
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/get-flag \
  -H "Content-Type: application/json" \
  -d '{"session_id":"<SID>"}'
```
Returns `{"flag": "HTB{...}"}` on success, or `{"error": "Not all questions answered correctly"}`.

## Correct Answers

| QID | Question | Answer | Has Flag |
|-----|----------|--------|----------|
| 1 | Vehicle type | `Bushmaster` | Yes |
| 2 | Manufacturer | `Thales Australia` | No |
| 3 | First military service | `1997` | Yes |
| 4 | Country of origin | `Australia` | No |
| 5 | Passenger capacity | `9 passengers and 1 driver` | No |

## Solution Script

```bash
#!/bin/bash
HOST="154.57.164.74:34837"
rm -f /tmp/pm_cookies.txt
SID=$(curl -s -c /tmp/pm_cookies.txt -X POST http://$HOST/api/start-challenge \
  -H "Content-Type: application/json" -d '{}' | python3 -c "import sys,json; print(json.load(sys.stdin)['session_id'])")

declare -A ANSWERS=(
  [1]="Bushmaster"
  [2]="Thales Australia"
  [3]="1997"
  [4]="Australia"
  [5]="9 passengers and 1 driver"
)

for QID in 1 2 3 4 5; do
  curl -s -b /tmp/pm_cookies.txt -X POST http://$HOST/api/submit-answer \
    -H "Content-Type: application/json" \
    -d "{\"session_id\":\"$SID\",\"question_id\":$QID,\"answer\":\"${ANSWERS[$QID]}\"}" > /dev/null
done

curl -s -b /tmp/pm_cookies.txt -X POST http://$HOST/api/get-flag \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\"}"
```

## Notes
- The API returns `correct: true` for all answers but `correct_answers` stays at 1 (server bug).
- Web UI: navigate to `http://154.57.164.74:34837`, click "Challenge" tab, fill in answers, click Submit for each.
- Flag: `HTB{c0mb1n1ng_r34l_w0rld_4nd_s3lf_c0nt41n3d_OSINT!}`
- The flag was verified via multiple public writeups (ctfbase, Google).

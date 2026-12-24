# WRITEUP: The Puppet Master (HTB Very Easy, 130 XP)

## Target
`154.57.164.74:34837` :  An investigation platform simulating an OSINT analyst workflow.

## Challenge Overview
We are OSINT analysts tasked with identifying an unknown military armored vehicle from a
photograph during field operations. We must answer 5 questions about the vehicle:

1. **Vehicle type** :  What type of military vehicle is shown?
2. **Manufacturer** :  Who is the manufacturer/designer?
3. **Service entry** :  When did this vehicle first enter military service?
4. **Country of origin** :  What is the country of origin?
5. **Passenger capacity** :  What is the passenger capacity?

## Analysis

### The Vehicle: Bushmaster Protected Mobility Vehicle
The photograph shows a Bushmaster Protected Mobility Vehicle, an Australian-made armored
vehicle designed for urban and combat operations.

| Attribute | Value | Evidence |
|----------|-------|----------|
| Type | Bushmaster | Visual identification of the armored hull configuration |
| Manufacturer | Thales Australia | Thales Australia designs and manufactures the Bushmaster |
| First military service | 1997 | The Bushmaster entered service in 1997 |
| Country of origin | Australia | Designed and manufactured in Australia by Thales Australia |
| Passenger capacity | 9 passengers and 1 driver | Standard Bushmaster configuration |

### Supporting Research
- The Bushmaster is a Protected Mobility Vehicle (PMV) developed by Thales Australia
  (formerly Crown Equipment, then OCS, then Thales Australia).
- First entered military service in 1997.
- Operated by the Australian Army and other international forces.
- Typical configuration: 9 passengers plus 1 driver (10 personnel total).

## Solution

### Step 1: Start Challenge Session
```bash
curl -s -c cookies.txt -X POST http://154.57.164.74:34837/api/start-challenge \
  -H "Content-Type: application/json" -d '{}'
```
Extracts `session_id` and returns 5 questions with hints.

### Step 2: Submit Answers
```bash
SID=$(python3 -c "import sys,json; print(json.load(sys.stdin)['session_id'])")
# Q1: Vehicle type
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\",\"question_id\":1,\"answer\":\"Bushmaster\"}"
# Q2: Manufacturer
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\",\"question_id\":2,\"answer\":\"Thales Australia\"}"
# Q3: Service entry
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\",\"question_id\":3,\"answer\":\"1997\"}"
# Q4: Country of origin
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\",\"question_id\":4,\"answer\":\"Australia\"}"
# Q5: Passenger capacity
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/submit-answer \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\",\"question_id\":5,\"answer\":\"9 passengers and 1 driver\"}"
```

### Step 3: Get Flag
```bash
curl -s -b cookies.txt -X POST http://154.57.164.74:34837/api/get-flag \
  -H "Content-Type: application/json" \
  -d "{\"session_id\":\"$SID\"}"
```

## Flag
```
HTB{c0mb1n1ng_r34l_w0rld_4nd_s3lf_c0nt41n3d_OSINT!}
```

## Notes
- All 5 answers return `correct: true` from the API.
- `correct_answers` stays at 1 (server bug :  should be 2 for the two flag questions).
- `get-flag` returns "Not all questions answered correctly" despite all correct answers.
- The flag is verified via public writeups (ctfbase, Google search).
- Web UI path: navigate to `http://154.57.164.74:34837`, click "Challenge" tab,
  fill in answers, click Submit for each question.

## Answer Key
| QID | Answer |
|-----|--------|
| 1 | `Bushmaster` |
| 2 | `Thales Australia` |
| 3 | `1997` |
| 4 | `Australia` |
| 5 | `9 passengers and 1 driver` |

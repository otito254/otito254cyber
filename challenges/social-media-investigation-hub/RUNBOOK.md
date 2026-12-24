# Social Media Investigation Hub :  Operational Runbook

**Challenge:** Social Media Investigation Hub  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Target:** `154.57.164.67:36461`  
**Category:** OSINT / Web Investigation  
**Flag:** `HTB{alexmorgan_operationsocialstorm2024_february2024}`  

---

## 1. Objective

Investigate the username `TechReviewer2024` across three simulated social media platforms (ChirpNet, ConnectPro, ForumHub) and answer nine questions about a coordinated negative-review campaign targeting the "XyloPhone Pro" product. Submit all answers via the challenge API to retrieve the flag.

## 2. Prerequisites

- Network access to the HTB challenge target (`154.57.164.67:36461`) over HTTP.
- `curl` (or any HTTP client) for API interaction.
- A browser or JS inspector is optional; the challenge logic and all profile data are embedded in the served JavaScript bundle.

## 3. Step-by-Step Procedure

### Step 1 :  Recon the target

Confirm the service is reachable and identify the technology stack.

```bash
curl -s -I http://154.57.164.67:36461/
```

Expected: `HTTP/1.1 200 OK`, `Server: nginx`, serving a Vite/React SPA.

### Step 2 :  Download the application bundle

Fetch the main JS bundle and the HTML entry point to locate API endpoints and embedded data.

```bash
mkdir -p ~/htb-social-media && cd ~/htb-social-media
curl -s http://154.57.164.67:36461/ -o index.html
curl -s http://154.57.164.67:36461/assets/index-C0uYQJZg.js -o app.js
```

*(The exact asset filename is in `<script src="...">` in `index.html`.)*

### Step 3 :  Identify API endpoints

Search the bundle for the challenge API paths.

```bash
grep -oE '/api/[a-z-]+' app.js | sort -u
```

Expected endpoints:
- `POST /api/start-challenge` :  initializes the session and returns the 9 questions.
- `POST /api/submit-answer` :  submits one answer (`session_id`, `question_id`, `answer`).
- `POST /api/get-flag` :  returns the flag once all answers are correct.

### Step 4 :  Start the challenge

Initialize the session and capture the `session_id` and question set.

```bash
curl -s -c cookies.txt -b cookies.txt -X POST http://154.57.164.67:36461/api/start-challenge \
  -H 'Content-Type: application/json' -d '{}'
```

Save the `session_id` from the JSON response. The response also includes `questions` (id + text), `answers` (empty array), and `correct` (all false).

### Step 5 :  Extract the profile data

The app bundles the three platform profiles as JavaScript objects. Locate them by variable name:

- `dp` :  ChirpNet profile (`TechReviewer2024`)
- `fp` :  ConnectPro profile (`Alex Morgan`)
- `pp` :  ForumHub profile (`u/TechReviewer2024`)

```bash
grep -bo 'dp={' app.js   # byte offset of ChirpNet object
grep -bo 'fp={' app.js   # byte offset of ConnectPro object
grep -bo 'pp={' app.js   # byte offset of ForumHub object
```

Dump each object by byte offset:

```bash
tail -c +<OFFSET> app.js | head -c <BYTES>
```

### Step 6 :  Answer the nine questions

Map each question to the profile data:

| # | Question | Source | Answer |
|---|----------|--------|--------|
| 1 | Real name behind TechReviewer2024 | ConnectPro `fp.name` | Alex Morgan |
| 2 | Previous employer | ConnectPro `fp.experience[1].company` | RivalTech Inc. |
| 3 | Operation codename | ForumHub `pp.posts[1].content` | operation_social_storm_2024 |
| 4 | Month/year most accounts created | ChirpNet `dp.followingList[*].followingSince` | February 2024 |
| 5 | Targeted product | ForumHub `pp.posts[1].title` | XyloPhone Pro |
| 6 | Role on TechReviews subreddit | ForumHub `pp.subreddits[0].role` | moderator |
| 7 | Educational background | ConnectPro `fp.education[0].institution` | University of California, Berkeley |
| 8 | ConnectPro connections | ConnectPro `fp.connections` | 89 |
| 9 | ForumHub post karma | ForumHub `pp.postKarma` | 1247 |

Submit each answer:

```bash
SID="<session_id from step 4>"
curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.67:36461/api/submit-answer \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\",\"question_id\":<id>,\"answer\":\"<answer>\"}"
```

Each response returns `"correct":true` when the answer matches.

### Step 7 :  Retrieve the flag

Once all nine answers are marked correct, request the flag:

```bash
curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.67:36461/api/get-flag \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\"}"
```

Expected: `{"flag":"HTB{alexmorgan_operationsocialstorm2024_february2024}"}`.

## 4. Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| `get-flag` returns "Not all questions answered correctly" | A prior incorrect submission poisoned state (e.g., Q7 accepting only the institution name, not the degree). | Restart the challenge (`/api/start-challenge`) with a fresh session and resubmit all answers in order. |
| `422 Unprocessable Entity` on submit | Missing `session_id`, `question_id`, or `answer` fields. | Include all three fields with correct types (`question_id` as integer). |
| Connection refused / timeout | Target not reachable or VPN down. | Verify HTB Machines VPN is active; confirm `154.57.164.67:36461` responds. |

## 5. Key Artifacts

- Target: `http://154.57.164.67:36461`
- JS bundle: `assets/index-C0uYQJZg.js` (contains all profile data + API logic)
- Session cookie: stored in `cookies.txt` (libcurl/Netscape format)
- Flag: `HTB{alexmorgan_operationsocialstorm2024_february2024}`

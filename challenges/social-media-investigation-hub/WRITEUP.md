# Social Media Investigation Hub :  Technical Writeup

**Challenge:** Social Media Investigation Hub  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Target:** `154.57.164.67:36461`  
**Flag:** `HTB{alexmorgan_operationsocialstorm2024_february2024}`

---

## 1. Challenge Overview

The challenge presents a simulated OSINT investigation hub: a single-page React/Vite application served over HTTP. The scenario describes a tech company ("XyloPhone Pro") facing suspicious negative reviews across multiple platforms. The task is to investigate the username `TechReviewer2024` across three platforms :  ChirpNet, ConnectPro, and ForumHub :  and answer nine questions about the coordinated campaign. Submitting correct answers via the challenge API yields the flag.

## 2. Reconnaissance

### 2.1 Service Discovery

```bash
nmap -Pn --top-ports 1000 154.57.164.67
curl -s -I http://154.57.164.67:36461/
```

- Host is up; port `36461/tcp` serves HTTP via nginx.
- `GET /` returns a minimal HTML shell (`<div id="root"></div>`) loading a Vite/React bundle.

### 2.2 Asset Enumeration

The HTML references:
- `/assets/index-C0uYQJZg.js` :  main application bundle (~183 KB, minified)
- `/assets/index-CqMeuCpJ.css` :  stylesheet

Downloading the JS bundle and grepping for API paths revealed the challenge surface:

```bash
grep -oE '/api/[a-z-]+' app.js | sort -u
# /api/get-flag
# /api/start-challenge
# /api/submit-answer
```

The bundle also contained strings indicating the quiz flow: "Answer all questions correctly to reveal the final flag", platform names (ChirpNet, ConnectPro, ForumHub), and the instruction text "Investigate the TechReviewer2024 account across all three platforms."

## 3. Challenge Logic

The application follows a three-step API flow:

1. `POST /api/start-challenge` :  Creates a session, returns 9 question objects (`id`, `question`), empty `answers`, `correct` flags, `explanations`, and a `session_id`. Sets a session cookie.
2. `POST /api/submit-answer` :  Body: `{session_id, question_id, answer}`. Returns `{correct, explanation, submitted}`.
3. `POST /api/get-flag` :  Body: `{session_id}`. Returns `{flag}` only if all answers are correct.

The session is cookie-backed (`credentials: include` on all fetch calls), so a cookie jar is required across requests.

## 4. Data Extraction

### 4.1 Where the profiles live

Rather than requiring external OSINT, the challenge embeds all three platform profiles directly in the JavaScript bundle as plain objects:

- `dp` :  ChirpNet profile (`TechReviewer2024`)
- `fp` :  ConnectPro profile (`Alex Morgan (Tech Reviewer)`)
- `pp` :  ForumHub profile (`u/TechReviewer2024`)

Locating them by byte offset:

```bash
grep -bo 'dp={' app.js   # 165834
grep -bo 'fp={' app.js   # 168301
grep -bo 'pp={' app.js   # 169434
```

Dumping each object with `tail -c +<offset> app.js | head -c <n>` recovered the full profile data.

### 4.2 Recovered profile data

**ChirpNet (`dp`) :  `TechReviewer2024`**
- Bio: "Honest tech reviews | DM for collaborations | #TechCommunity"
- Joined: February 2024; Location: San Francisco, CA
- Following: 245; Followers: 67
- Following list (all created Feb–Mar 2024): ReviewMaster_Bob, TechTruth_Sally, HonestConsumer_Jane, ProductTester_Mike, RealReviews_Lisa

**ConnectPro (`fp`) :  Alex Morgan**
- Headline: "Technology Reviewer | Product Analysis Specialist"
- Connections: 89; Created: January 2024
- Experience:
  - Freelance Technology Reviewer (Jan 2024 – Present)
  - Marketing Specialist at **RivalTech Inc.** (Jan 2021 – Dec 2023)
- Education: **University of California, Berkeley**, B.S. in Marketing (2017–2021)

**ForumHub (`pp`) :  `u/TechReviewer2024`**
- Post karma: 1,247; Comment karma: 567; Account age: 2 months
- Subreddits: TechReviews (**moderator**, 24 posts this month), ProductTesting, MarketingTips
- Key post: "XyloPhone Pro Campaign Coordination" (r/ProductTesting, 1 month ago) containing scripted negative talking points and the line: "We're running **operation_social_storm_2024** next week."

## 5. Question-to-Evidence Mapping

| # | Question | Evidence Source | Answer |
|---|----------|-----------------|--------|
| 1 | Real name behind TechReviewer2024 | ConnectPro `fp.name` | Alex Morgan |
| 2 | Previous employer | ConnectPro `fp.experience[1].company` | RivalTech Inc. |
| 3 | Operation codename | ForumHub `pp.posts[1].content` | operation_social_storm_2024 |
| 4 | Month/year most accounts created | ChirpNet `dp.followingList[*].followingSince` | February 2024 |
| 5 | Targeted product | ForumHub `pp.posts[1].title` | XyloPhone Pro |
| 6 | Role on TechReviews subreddit | ForumHub `pp.subreddits[0].role` | moderator |
| 7 | Educational background | ConnectPro `fp.education[0].institution` | University of California, Berkeley |
| 8 | ConnectPro connections | ConnectPro `fp.connections` | 89 |
| 9 | ForumHub post karma | ForumHub `pp.postKarma` | 1247 |

### 5.1 Notable nuance

Question 7 accepts only the institution name ("University of California, Berkeley"), not the full degree string. Submitting the degree first returned incorrect; resubmitting with just the institution was accepted.

## 6. Exploitation / Solution Execution

A `curl`-based driver was used to automate the flow:

```bash
SID="<session_id>"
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

for id in 1 2 3 4 5 6 7 8 9; do
  curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.67:36461/api/submit-answer \
    -H 'Content-Type: application/json' \
    -d "{\"session_id\":\"$SID\",\"question_id\":$id,\"answer\":\"${ANS[$id]}\"}"
done

curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.67:36461/api/get-flag \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\"}"
```

All nine submissions returned `"correct":true`. The final `get-flag` call returned:

```
{"flag":"HTB{alexmorgan_operationsocialstorm2024_february2024}"}
```

## 7. Tools Used

- `nmap` :  port/service reconnaissance
- `curl` :  HTTP client for API interaction and cookie handling
- `grep` / byte-offset extraction :  static analysis of the minified JS bundle
- No external OSINT platforms were required; all data was self-contained in the challenge bundle.

## 8. Remediation / Lessons Learned

- **In-app data exposure:** The challenge demonstrates that client-side bundles can contain full investigation datasets. In real engagements, assume frontend code may leak sensitive context.
- **Coordinated inauthentic behavior:** Sock-puppet networks are detectable via cross-platform username correlation, shared creation windows, and identical messaging templates.
- **Moderator abuse:** Trusted community roles (subreddit moderator) can be weaponized to amplify inauthentic content; platforms should audit moderator activity during review campaigns.

# The Suspicious Domain :  Operational Runbook

**Challenge:** The Suspicious Domain  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Target:** `154.57.164.74:35188`  
**Category:** WHOIS / Domain Intelligence  
**Flag:** `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`  

---

## 1. Objective

Investigate the domain `alexmorgan-reviews.net` :  flagged as part of the same astroturfing campaign as the `TechReviewer2024` social media profile :  and uncover the contact details hidden in its WHOIS record. Answer nine WHOIS-analysis questions via the challenge API to retrieve the flag.

## 2. Prerequisites

- Network access to `154.57.164.74:35188` over HTTP.
- `curl` for API interaction.
- Public WHOIS/DNS return no data for this domain (simulated); all WHOIS records are embedded in the challenge's "DomainScope" React app.

## 3. Step-by-Step Procedure

### Step 1 :  Recon the target

Confirm the service and identify the stack.

```bash
curl -s -I http://154.57.164.74:35188/
# HTTP/1.1 200 OK, Server: nginx, Vite/React SPA
```

Public WHOIS and DNS return empty (domain not in real registry), confirming the data lives inside the app.

### Step 2 :  Download the application bundle

```bash
cd /home/scop/.hermes/cache/scratch
curl -s http://154.57.164.74:35188/ -o index.html
curl -s http://154.57.164.74:35188/assets/index-Dc0M1x5e.js -o app.js
```

### Step 3 :  Identify API endpoints

```bash
grep -oE '/api/[a-z-]+' app.js | sort -u
# /api/get-flag
# /api/start-challenge
# /api/submit-answer
```

### Step 4 :  Start the challenge

```bash
curl -s -c cookies.txt -b cookies.txt -X POST http://154.57.164.74:35188/api/start-challenge \
  -H 'Content-Type: application/json' -d '{}'
```

Capture the `session_id` and the 9 questions.

### Step 5 :  Extract the embedded WHOIS data

Locate the WHOIS block in the bundle:

```bash
grep -bo 'WHOIS & Registration Data' app.js
# ~150500
tail -c +150500 app.js | head -c 2600
```

Recovered WHOIS record:

```
Domain Name: ALEXMORGAN-REVIEWS.NET
Registry Domain ID: D12345678-LNIC
Registrar: NetRegistry Solutions Inc.
Creation Date: 2024-01-20T14:22:15Z
Updated Date: 2024-02-15T10:30:00Z
Expiry Date: 2025-01-20T14:22:15Z
WHOIS Privacy: Disabled

Registrant Contact:
  Name: Alex Morgan
  Organization: Morgan Tech Reviews LLC
  Street: 1247 Silicon Valley Blvd, Suite 200
  City: San Jose, California 95110, US
  Phone: +1-408-555-0987
  Email: alex.morgan@tempmail.com

Administrative Contact: [Same as Registrant]
Technical Contact: [Same as Registrant]
Domain Status: clientTransferProhibited
```

Also from the bundle's Website Preview / Latest Reviews section: the actor gives negative reviews to **TechFlow** products (TechFlow Pro X1: 2/5; TechFlow Analytics Suite: 1/5) and a glowing review to competitor CloudSync Enterprise (5/5) :  so TechFlow is the targeted company.

DNS section: 4 GitHub Pages IPs configured (185.199.108.153, .109.153, .110.153, .111.153).

### Step 6 :  Answer the nine questions

| # | Question | Answer | Source |
|---|----------|--------|--------|
| 1 | Registrant's email address | alex.morgan@tempmail.com | WHOIS Registrant Contact |
| 2 | Complete phone number (with country code) | +1-408-555-0987 | WHOIS Registrant Contact |
| 3 | Domain creation date (YYYY-MM-DD) | 2024-01-20 | WHOIS Creation Date |
| 4 | Organization name | Morgan Tech Reviews LLC | WHOIS Registrant Contact |
| 5 | City in registrant's address | San Jose | WHOIS Registrant Contact |
| 6 | Domain's transfer status | clientTransferProhibited | WHOIS Domain Status |
| 7 | Company being targeted | TechFlow | Website Preview / Latest Reviews |
| 8 | Email service the actor uses | TempMail | WHOIS email (tempmail.com) |
| 9 | GitHub Pages IPs configured | 4 | DNS Records / A Records |

Note: Q8 accepts "TempMail" (not "tempmail.com"). Q3 accepts the date only.

Submit each answer:

```bash
SID="<session_id>"
curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.74:35188/api/submit-answer \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\",\"question_id\":<id>,\"answer\":\"<answer>\"}"
```

### Step 7 :  Retrieve the flag

```bash
curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.74:35188/api/get-flag \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\"}"
# {"flag":"HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}"}
```

## 4. Troubleshooting

| Issue | Fix |
|-------|-----|
| Q8 rejected with "tempmail.com" | Use "TempMail" instead. |
| "The question is already answered" | That question was already submitted correctly; move on. |
| `get-flag` says not all correct | Re-verify each answer; Q3 needs `YYYY-MM-DD` format only. |
| Public WHOIS returns "No match" | Expected :  data is simulated inside the app bundle. |

## 5. Key Artifacts

- Target: `http://154.57.164.74:35188`
- JS bundle: `assets/index-Dc0M1x5e.js` (contains WHOIS + site content + API logic)
- Session cookie: `cookies.txt`
- Flag: `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`

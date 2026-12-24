# The Suspicious Domain :  Technical Writeup

**Challenge:** The Suspicious Domain  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Target:** `154.57.164.74:35188`  
**Flag:** `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`

---

## 1. Challenge Overview

The challenge presents the "DomainScope" domain-intelligence platform, a Vite/React SPA. The scenario links domain `alexmorgan-reviews.net` to the `TechReviewer2024` astroturfing campaign. The task is to extract the domain's WHOIS contact details and answer nine questions, submitting them through the challenge API to obtain the flag.

## 2. Reconnaissance

### 2.1 Service Discovery

```bash
curl -s -I http://154.57.164.74:35188/
# HTTP/1.1 200 OK, Server: nginx
```

`GET /` returns a minimal HTML shell loading `/assets/index-Dc0M1x5e.js` (Vite/React bundle).

### 2.2 Real-World WHOIS/DNS (Negative Results)

```bash
whois alexmorgan-reviews.net
# No match for domain "ALEXMORGAN-REVIEWS.NET"

dig alexmorgan-reviews.net ANY +short
# (no records)
```

The domain does not exist in the public registry and has no DNS records :  all WHOIS/intelligence data is simulated and embedded inside the challenge application bundle.

### 2.3 Bundle Analysis

Downloaded `app.js` (171,488 bytes) and located the API surface:

```bash
grep -oE '/api/[a-z-]+' app.js | sort -u
# /api/start-challenge
# /api/submit-answer
# /api/get-flag
```

Flow:
1. `POST /api/start-challenge` → returns `{session_id, questions[9], answers[], correct[]}`
2. `POST /api/submit-answer` → body `{session_id, question_id, answer}`
3. `POST /api/get-flag` → body `{session_id}`, returns `{flag}` only when all correct

Session is cookie-backed (`credentials: include`), requiring a cookie jar across calls.

## 3. Embedded WHOIS Data

The WHOIS record is rendered from a template string inside the bundle (offset ~150500):

```
Domain Name: ALEXMORGAN-REVIEWS.NET
Registry Domain ID: D12345678-LNIC
Registrar: NetRegistry Solutions Inc.
Creation Date: 2024-01-20T14:22:15Z
Updated Date: 2024-02-15T10:30:00Z
Registry Expiry Date: 2025-01-20T14:22:15Z
Registrar IANA ID: 1659
WHOIS Privacy: Disabled
Domain Status: clientTransferProhibited

Registrant Contact:
  Name: Alex Morgan
  Organization: Morgan Tech Reviews LLC
  Street: 1247 Silicon Valley Blvd, Suite 200
  City: San Jose
  State: California
  Postal Code: 95110
  Country: US
  Phone: +1-408-555-0987
  Email: alex.morgan@tempmail.com

Administrative Contact: [Same as Registrant]
Technical Contact: [Same as Registrant]
```

## 4. Supporting Evidence (Site Content)

The bundle's "Website Preview & Content Analysis" section shows the actor's site "Morgan Tech Reviews" publishing:

| Product | Rating | Review |
|---------|--------|--------|
| TechFlow Pro X1 | 2/5 | "Overpriced and underdelivers on key features..." |
| CloudSync Enterprise | 5/5 | "Best solution we've tested for enterprise needs..." |
| TechFlow Analytics Suite | 1/5 | "Terrible customer support and buggy interface..." |

TechFlow products receive negative reviews while competitor CloudSync Enterprise is praised :  confirming TechFlow as the targeted company.

The "DNS Records" section lists 4 GitHub Pages A-record IPs: `185.199.108.153`, `.109.153`, `.110.153`, `.111.153`.

The threat-analysis section notes shared Google Analytics ID `G-TECHFLOW4472891` across `alexmorgan-reviews.net`, `alexmorgan-reviews.com`, `alex-morgan.net`, and use of `tempmail.com` disposable email.

## 5. Question-to-Evidence Mapping

| # | Question | Answer | Source |
|---|----------|--------|--------|
| 1 | Registrant's email address | alex.morgan@tempmail.com | WHOIS Registrant Contact |
| 2 | Phone number with country code | +1-408-555-0987 | WHOIS Registrant Contact |
| 3 | Domain creation date (YYYY-MM-DD) | 2024-01-20 | WHOIS Creation Date |
| 4 | Organization name | Morgan Tech Reviews LLC | WHOIS Registrant Contact |
| 5 | City in registrant's address | San Jose | WHOIS Registrant Contact |
| 6 | Domain's transfer status | clientTransferProhibited | WHOIS Domain Status |
| 7 | Company being targeted | TechFlow | Website Preview / Latest Reviews |
| 8 | Email service the actor uses | TempMail | WHOIS email domain |
| 9 | GitHub Pages IPs configured | 4 | DNS A Records |

### Answer-format notes
- Q3 requires `YYYY-MM-DD` only (`2024-01-20`), not the full timestamp.
- Q8 accepts `TempMail`, not `tempmail.com`.
- Q7 answer derived from site review content, not the WHOIS record itself.

## 6. Solution Execution

A `curl`-based driver automated the flow:

```bash
SID="<session_id from /api/start-challenge>"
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
for id in 1 2 3 4 5 6 7 8 9; do
  curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.74:35188/api/submit-answer \
    -H 'Content-Type: application/json' \
    -d "{\"session_id\":\"$SID\",\"question_id\":$id,\"answer\":\"${ANS[$id]}\"}"
done
curl -s -b cookies.txt -c cookies.txt -X POST http://154.57.164.74:35188/api/get-flag \
  -H 'Content-Type: application/json' \
  -d "{\"session_id\":\"$SID\"}"
```

All nine submissions returned `"correct":true`. Final response:

```json
{"flag":"HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}"}
```

## 7. Tools Used

- `curl` :  HTTP client, cookie handling, API submission
- `whois`, `dig` :  confirmed domain is not in public registry (simulated data)
- `grep` / byte-offset extraction :  static analysis of minified JS bundle

## 8. Lessons Learned

- **Disabled WHOIS privacy is an information goldmine:** Full name, org, address, phone, and email were exposed with no redaction.
- **Disposable email is a red flag:** `tempmail.com` indicates an actor avoiding attribution, yet the email domain still links to a disposable-email infrastructure cluster.
- **Frontend bundles leak full datasets:** Like the previous challenge, all investigation data was embedded client-side; real-world implications mirror this (SPAs often over-expose context in JavaScript).
- **Cross-reference content with registration:** The targeted company (TechFlow) was only identifiable from the site's review content, not the WHOIS record :  registration data identifies the actor, content reveals the victim.

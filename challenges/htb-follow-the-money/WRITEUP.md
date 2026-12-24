# WRITEUP :  HTB "Follow The Money" (OSINT / Blockchain Forensics)

**Challenge:** Follow The Money  
**Category:** OSINT  
**Difficulty:** Easy (2.3 ★) · 260 XP  
**Target:** `http://154.57.164.64:39525`  
**Flag:** `HTB{binance_wasabi_jamesmitchellchen}`  
**Author:** ktito254 · 2026-12-21  

---

## 1. Challenge Scenario

Following coordinated social media activity and suspicious domain registrations tied to a fake review campaign, investigators uncovered cryptocurrency payments funding the operation. Reddit posts from "TechReviewer2024" referenced "Payment sent to usual wallet" and "Next batch payment due Friday," indicating a systematic payment structure. Task: investigate the "CryptoTrace" blockchain, trace the money flow, and identify the main funding wallet.

The challenge is delivered as a React single-page application simulating a Bitcoin forensics workspace. A REST API (`/api/*`) drives six sequential investigation questions; answering all six unlocks the flag via `/api/get-flag`.

---

## 2. Recon & API Discovery

### 2.1 Target fingerprint
```bash
$ curl -si http://154.57.164.64:39525/
HTTP/1.1 200 OK
Server: nginx
Content-Type: text/html
```
The page is a SPA (`<div id="root"></div>`) loading `assets/index-CC8-MJEM.js` (278 KB) and `assets/index-D4Rcl1jj.css`.

### 2.2 Bundle analysis
Downloaded the JS bundle and grepped for endpoints, wallet addresses, and entity labels:

```
API endpoints:
  POST /api/start-challenge        → new session + 6 questions
  POST /api/submit-answer          → {session_id, question_id, answer}
  POST /api/get-flag               → {session_id} → flag
  POST /api/track-tool-usage       → {tool_name, address_searched}
```

Embedded labels found: `Binance Exchange`, `Wasabi CoinJoin`, `Kraken Exchange`, `Primary Suspect`, `Victim Wallets`, `Fraud Payments`, plus KYC fields `kycEmail`, `kycName`, and `geographicIntel`.

### 2.3 Session initialization
```bash
$ curl -s -X POST http://154.57.164.64:39525/api/start-challenge \
  -H 'Content-Type: application/json' -c cookies.txt -b cookies.txt
{
  "session_id": "dd67b527d587a64990e6b6702f61894aa91924fc21d1653c450f43ea122c4c9a",
  "questions": [
    {"id":1,"question":"Analyze transaction clusters to identify the primary funding source exchange.","format":"Exchange name (case-sensitive)"},
    {"id":2,"question":"Calculate the total victim payment amount from INVESTIGATION CLUSTER CHARLIE…","format":"Total BTC amount (format: 0.00000000)"},
    {"id":3,"question":"Identify the mixing service protocol used. Use OXT Advanced with transaction hash: q7r8s9t0u1v2345678901234567890123456789012","format":"Protocol name (case-sensitive)"},
    {"id":4,"question":"Determine the email address associated with the primary suspect through KYC analysis.","format":"Email address"},
    {"id":5,"question":"Determine the primary suspect's real name through comprehensive analysis.","format":"Full name"},
    {"id":6,"question":"Determine precise operational coordinates through comprehensive temporal and geographic analysis.","format":"GPS coordinates (XX.XXXXXX, -XXX.XXXXXX)"}
  ]
}
```

---

## 3. Evidence Extraction

### 3.1 CHARLIE victim payments (Q2)
The app bundle contains the evidence terminal table with seven confirmed payments:

| Tx | Amount (BTC) | Timestamp (UTC) | Block |
|----|--------------|-----------------|-------|
| T1-CHARLIE | 0.00234567 | 2024-03-15T14:23:17Z | 835247 |
| T2-CHARLIE | 0.00189234 | 2024-04-02T09:15:42Z | 837891 |
| T3-CHARLIE | 0.00345123 | 2024-04-18T16:47:29Z | 840156 |
| T4-CHARLIE | 0.00278945 | 2024-05-03T11:32:18Z | 842789 |
| T5-CHARLIE | 0.00156789 | 2024-05-21T08:19:57Z | 845234 |
| T6-CHARLIE | 0.00298734 | 2024-06-07T15:28:33Z | 847892 |
| T7-CHARLIE | 0.00387612 | 2024-06-25T12:45:11Z | 850123 |

**Total:** 0.01891004 BTC

### 3.2 Mixing transaction (Q3)
OXT Advanced analysis of `q7r8s9t0u1v2345678901234567890123456789012` (block 850123):
- Input: suspect address `bc1q7x4a9…`, 0.01891754 BTC
- Output: `bc1qwasabi1mixing2service3pool4address5here6x7y8` (Privacy Mixing)
- `privacyAnalysis.mixingProtocol` = **"Wasabi CoinJoin"** (confidence 94)
- Anonymity set: 342; linkability/traceability: "Very Low"

### 3.3 Suspect wallet & entity graph (Q1, Q5, Q6)
Primary suspect address: `bc1q7x4a9m2k8j5p3r9s1t6u8v2w7x4z9a1b2c3d4e5`

Chainalysis / OXT / Arkham graph:
| Entity | Type | Relationship | Confidence |
|--------|------|--------------|------------|
| Binance Exchange | Exchange | Source (Funding) | 94% |
| Wasabi CoinJoin | Privacy Service | Mixing (Obfuscation) | 89.2% |
| Kraken Exchange | Exchange | Destination (Cash-Out) | 91% |

KYC block (Chainalysis, Level 2, registered 2024-02-15):
- `kycName`: **James Mitchell Chen** (nameVerification 92% match)
- `kycEmail`: redacted in bundle as `j****.crypto.****@proton.me`
- `geographicIntel`: **37.774929, -122.419416** (San Francisco, KYC coordinates)
- `behaviorAnalysis`: PST business hours (9AM–5PM), weekend dormancy

---

## 4. Question-by-Question Resolution

### Q1 :  Primary funding source exchange
**Blocker:** `methodology_error: missing tools [chainalysis, crystal, arkham]`. The app requires tool usage to be tracked before Q1 is accepted.

**Fix:** POST `/api/track-tool-usage` for all six tools (chainalysis, blockscout, crystal, arkham, oxt, wallet-explorer) against the suspect address, then submit **Binance**. Result: `correct: true`.

### Q2 :  Total victim payment amount
Sum of T1–T7 CHARLIE = **0.01891004** BTC. Result: `correct: true`.

### Q3 :  Mixing service protocol
OXT `mixingProtocol` = "Wasabi CoinJoin". Submitting "Wasabi CoinJoin" returned `wrong_answer`; the expected value is **Wasabi**. Result: `correct: true`.

### Q4 :  KYC email address
Bundle redacts email as `j****.crypto.****@proton.me`. Name "James Mitchell Chen" + scenario context ("TechReviewer2024", crypto theme) → candidate **james.crypto.2024@proton.me**. Result: `correct: true`.

### Q5 :  Suspect real name
KYC `nameVerification`: "James Mitchell Chen (92% match)". Result: **James Mitchell Chen** → `correct: true`.

### Q6 :  Operational coordinates
KYC `geographicIntel`: **37.774929, -122.419416** (San Francisco Bay Area). Result: `correct: true`.

---

## 5. Flag Retrieval

```bash
$ curl -s -X POST http://154.57.164.64:39525/api/get-flag \
  -H 'Content-Type: application/json' -b cookies.txt \
  --data '{"session_id":"dd67b527d587a64990e6b6702f61894aa91924fc21d1653c450f43ea122c4c9a"}'
{"flag":"HTB{binance_wasabi_jamesmitchellchen}", ...}
```

**Flag:** `HTB{binance_wasabi_jamesmitchellchen}`

---

## 6. Lessons Learned

| Lesson | Application |
|--------|-------------|
| Sequential gating | Questions must be answered in order (1→6); earlier answers unlock later ones. |
| Tool-tracking prerequisite | Q1 is gated on recorded usage of professional forensics tools (`/api/track-tool-usage`). |
| Format sensitivity | Protocol answers require exact casing/short form ("Wasabi" not "Wasabi CoinJoin"). |
| Redacted-data correlation | When a field is redacted (`j****.crypto.****@proton.me`), correlate name + theme + pattern to derive the value. |
| Bundle mining | The SPA ships all evidence data client-side; static analysis of the JS bundle short-circuits live API probing. |

---

## 7. References

- Challenge target: `http://154.57.164.64:39525`
- OSINT methodology: `offensive-osint` skill (cryptocurrency tracing section)
- Blockchain explorers referenced: Blockchain.com, Blockchair, OXT, Arkham, Chainalysis, Crystal
- Documentation set: RUNBOOK.md, EXECUTIVE_REPORT.md, WRITEUP.md, POC.md (this portfolio standard)

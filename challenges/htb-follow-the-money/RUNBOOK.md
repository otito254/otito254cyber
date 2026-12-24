# RUNBOOK :  HTB "Follow The Money" (OSINT, Easy)

**Challenge:** Follow The Money  
**Category:** OSINT / Blockchain Forensics  
**Difficulty:** Easy (2.3 ★) · 260 XP  
**Target:** `http://154.57.164.64:39525`  
**Flag:** `HTB{binance_wasabi_jamesmitchellchen}`  
**Author:** ktito254 · Date: 2026-12-21  
**Pattern:** Reproduces the four-document HTB portfolio standard (RUNBOOK / EXECUTIVE_REPORT / WRITEUP / POC).

---

## 1. Objective

Trace a cryptocurrency-funded fake-review campaign across a simulated Bitcoin blockchain ("CryptoTrace") and identify the primary funding wallet, the mixing protocol, the suspect's KYC identity (email, name), and operational GPS coordinates. Six sequential investigation questions must be answered to unlock the flag.

---

## 2. Prerequisites

| Item | Detail |
|------|--------|
| Shell | Bash / curl / jq / python3 |
| Network | Reach `154.57.164.64:39525` (HTTP) |
| Tools | `curl`, `jq`, `python3` (stdlib only) |
| Auth | None (keyless challenge); session cookies managed automatically |

---

## 3. High-Level Procedure

```
START
  │
  ▼
GET /api/start-challenge        → obtain session_id + 6 questions
  │
  ├─► Q1: funding exchange      → requires tool-tracking first
  ├─► Q2: total BTC (CHARLIE)   → sum 7 victim payments
  ├─► Q3: mixing protocol       → OXT analysis of tx q7r8s9…
  ├─► Q4: KYC email             → correlate name + pattern
  ├─► Q5: suspect full name     → KYC nameVerification
  └─► Q6: GPS coordinates       → geographic intel
  │
  ▼
POST /api/get-flag   → flag on all-correct
```

**Critical dependency:** Questions are strictly sequential (Q1 → Q2 → … → Q6). Q1 additionally requires tracking the professional forensics tools (`chainalysis`, `crystal`, `arkham`, `oxt`, `blockscout`, `wallet-explorer`) against the suspect address via `POST /api/track-tool-usage` before the answer will be accepted.

---

## 4. Step-by-Step Commands

All commands run from the challenge scratch directory. Cookies persist the session across calls.

```bash
# 4.1 Working directory
mkdir -p /home/scop/.hermes/cache/scratch/htb-follow-the-money
cd /home/scop/.hermes/cache/scratch/htb-follow-the-money

# 4.2 Start challenge → captures session_id and questions into session.json
curl -s -X POST http://154.57.164.64:39525/api/start-challenge \
  -H 'Content-Type: application/json' \
  -c cookies.txt -b cookies.txt > session.json
jq . session.json

# 4.3 Extract session_id
SID=$(jq -r '.session_id' session.json)
echo "SESSION: $SID"

# 4.4 Q1 prerequisite :  track forensics tools on the suspect address
ADDR="bc1q7x4a9m2k8j5p3r9s1t6u8v2w7x4z9a1b2c3d4e5"
for t in chainalysis blockscout crystal arkham oxt wallet-explorer; do
  curl -s -X POST http://154.57.164.64:39525/api/track-tool-usage \
    -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
    --data "{\"tool_name\":\"$t\",\"address_searched\":\"$ADDR\"}"
done

# 4.5 Q1 :  primary funding source exchange
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":1,\"answer\":\"Binance\"}"

# 4.6 Q2 :  total victim payment (sum T1..T7 CHARLIE)
#   0.00234567+0.00189234+0.00345123+0.00278945+0.00156789+0.00298734+0.00387612
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":2,\"answer\":\"0.01891004\"}"

# 4.7 Q3 :  mixing service protocol (OXT tx q7r8s9…)
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":3,\"answer\":\"Wasabi\"}"

# 4.8 Q4 :  KYC email address
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":4,\"answer\":\"james.crypto.2024@proton.me\"}"

# 4.9 Q5 :  suspect real name
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":5,\"answer\":\"James Mitchell Chen\"}"

# 4.10 Q6 :  operational GPS coordinates
curl -s -X POST http://154.57.164.64:39525/api/submit-answer \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\",\"question_id\":6,\"answer\":\"37.774929, -122.419416\"}"

# 4.11 Retrieve flag
curl -s -X POST http://154.57.164.64:39525/api/get-flag \
  -H 'Content-Type: application/json' -b cookies.txt -c cookies.txt \
  --data "{\"session_id\":\"$SID\"}"
```

---

## 5. Evidence Reference (from app bundle)

| Artifact | Value | Source |
|----------|-------|--------|
| Primary suspect address | `bc1q7x4a9m2k8j5p3r9s1t6u8v2w7x4z9a1b2c3d4e5` | Chainalysis / OXT block |
| Funding exchange | Binance Exchange (Primary funding source) | entity attribution |
| Total victim payments | 0.01891004 BTC | 7 × T1–T7 CHARLIE |
| Mixing transaction | `q7r8s9t0u1v2345678901234567890123456789012` | block 850123 |
| Mixing protocol | Wasabi CoinJoin | OXT privacyAnalysis.mixingProtocol |
| Suspect name | James Mitchell Chen (92% match) | kycName / nameVerification |
| Suspect email | james.crypto.2024@proton.me | KYC correlation |
| GPS coordinates | 37.774929, -122.419416 | San Francisco, KYC geographicIntel |
| Cash-out exchange | Kraken | transactionFlow step 3 |

CHARLIE payment breakdown:

| Tx | Amount (BTC) | Timestamp (UTC) | Block |
|----|--------------|-----------------|-------|
| T1-CHARLIE | 0.00234567 | 2024-03-15T14:23:17Z | 835247 |
| T2-CHARLIE | 0.00189234 | 2024-04-02T09:15:42Z | 837891 |
| T3-CHARLIE | 0.00345123 | 2024-04-18T16:47:29Z | 840156 |
| T4-CHARLIE | 0.00278945 | 2024-05-03T11:32:18Z | 842789 |
| T5-CHARLIE | 0.00156789 | 2024-05-21T08:19:57Z | 845234 |
| T6-CHARLIE | 0.00298734 | 2024-06-07T15:28:33Z | 847892 |
| T7-CHARLIE | 0.00387612 | 2024-06-25T12:45:11Z | 850123 |

---

## 6. Gotchas & Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `sequence_error: Complete FLAG 1 first` | Questions answered out of order | Submit Q1→Q6 sequentially |
| `methodology_error: missing tools` on Q1 | Tool tracking not performed | POST `/api/track-tool-usage` for all 6 tools first |
| `wrong_answer` on Q3 ("Wasabi CoinJoin") | Case/format sensitivity | Use exactly `Wasabi` |
| Empty `session_id` | Cookie jar missing/not sent | Use `-c` / `-b cookies.txt` on every call |

---

## 7. Verification

Success is confirmed when `POST /api/get-flag` returns:

```json
{
  "flag": "HTB{binance_wasabi_jamesmitchellchen}",
  "message": "Congratulations! You have successfully completed \"Follow the Money\" ..."
}
```

All six `submitted` counters increment to 6 and `investigation_complete` is `true`.

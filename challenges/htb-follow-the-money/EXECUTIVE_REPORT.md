# EXECUTIVE REPORT :  HTB "Follow The Money"

**Classification:** Internal :  Management Summary  
**Challenge:** Follow The Money (HTB OSINT, Easy)  
**Target:** `http://154.57.164.64:39525`  
**Flag:** `HTB{binance_wasabi_jamesmitchellchen}`  
**Prepared by:** ktito254 · 2026-12-21  

---

## 1. Bottom Line Up Front (BLUF)

The simulated cryptocurrency-funded fake-review operation was fully traced. The primary funding wallet was attributed to **James Mitchell Chen**, whose funds originated from **Binance Exchange**, were distributed to seven victim wallets, and were ultimately obfuscated through **Wasabi CoinJoin** before cash-out via **Kraken**. The suspect operates from the **San Francisco Bay Area (37.774929, -122.419416)** and can be contacted at **james.crypto.2024@proton.me**. All six investigative questions were answered correctly and the challenge flag was captured.

---

## 2. Investigation Scope

| Parameter | Value |
|-----------|-------|
| Target host | `154.57.164.64:39525` |
| Analysis domain | Simulated Bitcoin blockchain ("CryptoTrace") |
| Evidence set | 7 victim payments (T1–T7 CHARLIE), 1 mixing transaction, KYC/intel records |
| Outcome | Flag captured; all suspects identified and located |

---

## 3. Key Findings

### 3.1 Primary Funding Source :  Binance Exchange
Entity attribution across Chainalysis, Crystal, and Arkham confirmed **Binance Exchange** as the primary funding source (confidence 94%). Funds flowed from Binance → Primary Suspect wallet beginning 2024-03-15.

### 3.2 Victim Payment Volume :  0.01891004 BTC
Seven confirmed victim payments (T1–T7 CHARLIE) were consolidated from the suspect wallet between March and June 2024, totaling **0.01891004 BTC**. Payments followed a structured, business-hours cadence consistent with a systematic campaign.

### 3.3 Obfuscation Method :  Wasabi CoinJoin
On 2024-06-25 (block 850123), the full consolidated balance (0.01891754 BTC, including fees) was sent to `bc1qwasabi1mixing2service3pool4address5here6x7y8`, a Wasabi CoinJoin mixing pool (coordinator pool #4721). Anonymity set of 342 addresses reduced linkability to "Very Low."

### 3.4 Cash-Out Destination :  Kraken Exchange
Post-mixing, funds were routed to Kraken (confidence 91%) as the cash-out exchange, representing the terminal identifiable point in the on-chain flow.

### 3.5 Suspect Attribution :  James Mitchell Chen
KYC analysis (Level 2, registered 2024-02-15) tied the primary suspect wallet to **James Mitchell Chen** (92% name match). Associated email: **james.crypto.2024@proton.me**.

### 3.6 Operational Location :  San Francisco, CA
Geographic intelligence and temporal analysis (PST business-hours operations, weekend dormancy) placed the suspect at **37.774929, -122.419416** (San Francisco Bay Area).

---

## 4. Money Flow Summary

```
Binance Exchange (Funding Source)
        │  0.00234567 BTC  ·  2024-03-15
        ▼
Primary Suspect Wallet
  bc1q7x4a9m2k8j5p3r9s1t6u8v2w7x4z9a1b2c3d4e5
        │  0.01891004 BTC total (7 victim payments T1–T7)
        ├─► Victim Wallets (Fraud Payments)
        │
        └─► 0.01891754 BTC  ·  2024-06-25  ·  block 850123
              ▼
        Wasabi CoinJoin Mixing Pool (Obfuscation)
              │
              └─► Kraken Exchange (Cash-Out Destination)
```

---

## 5. Risk Assessment

| Factor | Rating | Rationale |
|--------|--------|-----------|
| Attribution confidence | High | Multi-tool KYC/entity cross-reference (92% name match) |
| Funds recovery feasibility | Low | Wasabi CoinJoin + exchange cash-out severs on-chain trace |
| Operational exposure | Medium | Fixed geographic cluster + PST operational pattern |
| Persistence threat | Medium | Systematic payment structure indicates repeat campaign |

---

## 6. Recommended Actions

1. **Law enforcement referral** :  Provide KYC records (James Mitchell Chen, james.crypto.2024@proton.me, San Francisco address) to the responsible jurisdiction.
2. **Exchange notification** :  Alert Binance (funding) and Kraken (cash-out) to freeze associated accounts and preserve records.
3. **Monitor for reuse** :  Track the suspect address and Proton email for future campaign activity; the structured payment model suggests recurrence.
4. **Defensive hardening** :  Review platforms targeted by the fake-review campaign for inauthentic behavior detection and reviewer KYC enforcement.

---

## 7. Conclusion

The "Follow the Money" investigation demonstrates end-to-end cryptocurrency OSINT: entity attribution, payment aggregation, mixing-protocol identification, KYC correlation, and geographic localization. The complete money trail :  from Binance funding through seven victim payments, Wasabi CoinJoin obfuscation, to Kraken cash-out :  was reconstructed and attributed to a single, geolocated individual. Flag: `HTB{binance_wasabi_jamesmitchellchen}`.

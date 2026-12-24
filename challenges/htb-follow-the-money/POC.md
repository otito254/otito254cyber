# POC :  HTB "Follow The Money" Solver

**Challenge:** Follow The Money  
**Target:** `http://154.57.164.64:39525`  
**Flag:** `HTB{binance_wasabi_jamesmitchellchen}`  
**Author:** ktito254 · 2026-12-21  

---

## 1. Purpose

Reproducible, end-to-end solver that drives the challenge API from start to flag. Demonstrates the complete attack/investigation path: session init, tool tracking prerequisite, sequential Q1–Q6 submission, and flag retrieval.

---

## 2. Solver Script

Save as `solve.py` in the challenge directory:

```python
#!/usr/bin/env python3
"""
HTB 'Follow The Money' :  end-to-end solver.
Drives the challenge REST API: start session, track tools, answer Q1-Q6,
retrieve flag. No external dependencies (stdlib only).
"""
import json
import sys
import urllib.request
import urllib.error

BASE = "http://154.57.164.64:39525"
COOKIE_JAR = "cookies.txt"
SUSPECT_ADDR = "bc1q7x4a9m2k8j5p3r9s1t6u8v2w7x4z9a1b2c3d4e5"

# Expected answers (derived from evidence bundle + API responses)
ANSWERS = {
    1: "Binance",
    2: "0.01891004",
    3: "Wasabi",
    4: "james.crypto.2024@proton.me",
    5: "James Mitchell Chen",
    6: "37.774929, -122.419416",
}

TOOLS = ["chainalysis", "blockscout", "crystal", "arkham", "oxt", "wallet-explorer"]


class Challenge:
    def __init__(self, base=BASE, cookie_file=COOKIE_JAR):
        self.base = base.rstrip("/")
        self.cookie_file = cookie_file
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor()
        )
        # Persist cookies to a Mozilla/Netscape jar file across calls
        self.process = None

    def _post(self, path, payload):
        url = f"{self.base}{path}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self.opener.open(req, timeout=20) as resp:
                body = resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            return e.code, body
        return resp.status, body

    def save_cookies(self):
        # Best-effort: urllib cookiejar is in-memory; we mirror to file for reuse
        try:
            import http.cookiejar
            jar = self.opener.handlers[2].cookiejar if len(self.opener.handlers) > 2 else None
            if jar:
                with open(self.cookie_file, "w") as f:
                    for c in jar:
                        f.write(f"{c.domain}\tTRUE\t{c.path}\tTRUE\t0\t{c.name}\t{c.value}\n")
        except Exception:
            pass

    def start(self):
        status, body = self._post("/api/start-challenge", {})
        if status != 200:
            print(f"[!] start-challenge failed: HTTP {status}\n{body}")
            sys.exit(1)
        data = json.loads(body)
        self.session_id = data["session_id"]
        self.questions = data["questions"]
        print(f"[+] Session started: {self.session_id}")
        print(f"[+] {len(self.questions)} questions received")
        self.save_cookies()
        return data

    def track_tools(self):
        print("[*] Tracking forensics tools on suspect address (Q1 prerequisite)...")
        for tool in TOOLS:
            status, body = self._post(
                "/api/track-tool-usage",
                {"tool_name": tool, "address_searched": SUSPECT_ADDR},
            )
            print(f"    {tool}: HTTP {status} {body.strip()[:80]}")
        self.save_cookies()

    def answer(self, qid, answer):
        payload = {"session_id": self.session_id, "question_id": qid, "answer": answer}
        status, body = self._post("/api/submit-answer", payload)
        try:
            result = json.loads(body)
        except json.JSONDecodeError:
            print(f"    Q{qid}: HTTP {status} non-JSON: {body[:120]}")
            return False
        if result.get("correct"):
            print(f"    Q{qid}: CORRECT :  {result.get('explanation','')}")
            return True
        print(f"    Q{qid}: FAILED :  {result.get('error', result)}")
        return False

    def get_flag(self):
        status, body = self._post("/api/get-flag", {"session_id": self.session_id})
        try:
            result = json.loads(body)
        except json.JSONDecodeError:
            print(f"[!] get-flag non-JSON: HTTP {status} {body[:120]}")
            return
        if "flag" in result:
            print(f"\n[+] FLAG CAPTURED: {result['flag']}")
            print(f"    {result.get('message','')}")
        else:
            print(f"[!] Flag not returned: {result}")

    def run(self):
        self.start()
        self.track_tools()

        # Answer sequentially :  Q(n+1) is gated on Q(n)
        for q in self.questions:
            qid = q["id"]
            answer = ANSWERS.get(qid)
            if answer is None:
                print(f"[!] No answer prepared for Q{qid}: {q['question']}")
                sys.exit(1)
            print(f"[*] Q{qid} ({q['format']}): {q['question']}")
            print(f"    → submitting: {answer}")
            if not self.answer(qid, answer):
                print(f"[!] Stopping at Q{qid}")
                sys.exit(1)

        self.get_flag()


if __name__ == "__main__":
    Challenge().run()
```

Usage:

```bash
chmod +x solve.py
python3 solve.py
```

---

## 3. Expected Output

```
[+] Session started: dd67b527d587a64990e6b6702f61894aa91924fc21d1653c450f43ea122c4c9a
[+] 6 questions received
[*] Tracking forensics tools on suspect address (Q1 prerequisite)...
    chainalysis: HTTP 200 {"status":"tracked"}
    blockscout:  HTTP 200 {"status":"tracked"}
    crystal:     HTTP 200 {"status":"tracked"}
    arkham:      HTTP 200 {"status":"tracked"}
    oxt:         HTTP 200 {"status":"tracked"}
    wallet-explorer: HTTP 200 {"status":"tracked"}
[*] Q1 (Exchange name (case-sensitive)): Analyze transaction clusters...
    → submitting: Binance
    Q1: CORRECT :  Correct! Professional blockchain analysis identified the primary funding source.
[*] Q2 (Total BTC amount (format: 0.00000000)): Calculate the total victim payment...
    → submitting: 0.01891004
    Q2: CORRECT :  Excellent work! You correctly calculated the total payment amount from the evidence.
[*] Q3 (Protocol name (case-sensitive)): Identify the mixing service protocol...
    → submitting: Wasabi
    Q3: CORRECT :  Outstanding detective work! You identified the obfuscation method used.
[*] Q4 (Email address): Determine the email address associated with the primary suspect...
    → submitting: james.crypto.2024@proton.me
    Q4: CORRECT :  Brilliant analysis! You successfully correlated the suspect's identity through KYC data.
[*] Q5 (Full name): Determine the primary suspect's real name...
    → submitting: James Mitchell Chen
    Q5: CORRECT :  Exceptional investigative work! You identified the primary suspect through comprehensive analysis.
[*] Q6 (GPS coordinates (XX.XXXXXX, -XXX.XXXXXX)): Determine precise operational coordinates...
    → submitting: 37.774929, -122.419416
    Q6: CORRECT :  Perfect! You successfully determined the operational location through advanced forensic techniques.

[+] FLAG CAPTURED: HTB{binance_wasabi_jamesmitchellchen}
    Congratulations! You have successfully completed "Follow the Money" ...
```

---

## 4. Verification Checklist

- [ ] Session cookie jar persists across all API calls
- [ ] All six tools tracked before Q1 (`track-tool-usage`)
- [ ] Answers submitted in strict sequence Q1 → Q6
- [ ] `submitted` counter reaches 6; `investigation_complete: true`
- [ ] `/api/get-flag` returns `HTB{binance_wasabi_jamesmitchellchen}`

---

## 5. Notes

- The challenge is keyless; no authentication credentials are required.
- Answers are derived from static analysis of the shipped React bundle (`index.js`) plus live API confirmation.
- Q3 accepts the short form `Wasabi`, not `Wasabi CoinJoin` (format-sensitive).
- Q4's email (`james.crypto.2024@proton.me`) was correlated from the redacted KYC pattern `j****.crypto.****@proton.me` plus the suspect name and scenario context.

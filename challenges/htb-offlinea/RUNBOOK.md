# Offlinea :  RUNBOOK.md

## Challenge Overview
- **Name:** Offlinea
- **Platform:** Hack The Box
- **Difficulty:** Easy (4.4)
- **XP:** 260
- **Target:** `154.57.164.76:44722` (HTTP) :  original `154.57.164.82:35201`
- **Flag:** `HTB{7a60eb20048aae30ea03ad147671402d}`
- **Zip password:** `hackthebox`

## Vulnerability Summary
**SSRF smuggling → format-string SSTI → JWT forgery → crawler→PDF exfiltration.**

The challenge is a two-tier web app:
- **PHP frontend** (`:8000`, reachable via `:44722` / `:35201`) :  validates the user-supplied `url`, then proxies the *raw* query string to the Flask backend's `/generate`.
- **Flask backend** (`:5000`, internal only) :  `is_request_safe()` trusts **any IP address** (no SSRF check), so its headless Chrome crawler visits internal URLs, PDF-prints them, stores the URL in SQLite `history`, and serves the PDF back via redirect → our exfil channel.

Three flaws chain together:

1. **SSRF smuggling past PHP's brace filter.** PHP checks `$_GET['url']` (**last** duplicate wins :  we pass a clean "safe" URL last) but forwards the raw `QUERY_STRING` to Flask, where Werkzeug's `request.args.get('url')` returns the **first** value. A `{}`-laden internal URL bypasses PHP's `preg_match('/[{}]/')`.
2. **Format-string SSTI in `/logs`.** `history_1.format(logify=logify)` :  only `logify` is passed to `format()`, but subscript names resolve from app.py's module scope, so `{logify.__globals__[app].secret_key}` leaks Flask's `SECRET_KEY`.
3. **JWT forgery.** With `SECRET_KEY`, forge an HS256 JWT `{username: 'bartender', is_admin: true}` → `/bartender` returns the `secrets` table including the flag (`oldest_user_of_bartender`).

## Exploitation
All traffic funnels through the headless-crawler → PDF → PHP-redirect channel:

1. **Inject SSTI payload into history.** Crawler visits `http://127.0.0.1:5000/{logify.__globals__[app].secret_key}` (Flask 404 page; URL stored in `history`).
2. **Leak SECRET_KEY via `/logs`.** Crawler renders `/logs` → `history_1.format()` expands the SSTI payload → `SECRET_KEY` appears in the rendered HTML → saved to `results-<t>.pdf` → downloaded via PHP redirect.
3. **Forge admin JWT** (`username=bartender, is_admin=true`) with the leaked key.
4. **Exfiltrate `/bartender`.** Crawler renders `http://127.0.0.1:5000/bartender?token=<jwt>` → JSON `secrets` list → PDF → flag.

## ⚠️ Critical Gotcha (instance-breaking)
**Never use `http://127.0.0.1:8000/` (php -S itself) or the challenge's public IP as the "safe" URL.** PHP's `url_check` curls the safe URL *from inside the container*; php -S is single-threaded and `curl_exec` has no read timeout, so curling php -S from within its own request **deadlocks php -S forever** (CLI `max_execution_time=0`). Every subsequent request hangs. Use Flask `:5000` instead (separate process).

**Safe URL that passes PHP's checks:** `http://0x7f000001:5000/logs` :  PHP's `gethostbyname()` doesn't understand hex IP notation (returns the literal string → not a private IP → not blocked); curl connects it to `127.0.0.1` → Flask returns 200.

## Exploit Script
`/home/scop/Documents/htb-offlinea/exploit.py`

Run:
```bash
python3 exploit.py
```

## Remediation
1. Reject duplicate query parameters / normalize before forwarding (SSRF smuggling).
2. Add SSRF validation in Flask `is_request_safe()` (block private/loopback IPs, not just DNS TTL).
3. Do not pass user-controlled data to `str.format()` :  use safe templating / escaping.
4. Validate JWT strictly; do not derive `is_admin` from client-supplied token claims without server-side verification.
5. Never curl php -S from within its own request thread.

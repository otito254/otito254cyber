# Offlinea :  EXECUTIVE_REPORT.md

## Executive Summary
**Challenge:** Offlinea (Easy, 4.4) | **Flag:** `HTB{7a60eb20048aae30ea03ad147671402d}`

An unauthenticated external attacker can read the administrator's secret store, including the flag, by chaining an SSRF smuggling flaw, a server-side template injection (SSTI), and insecure JWT handling. No credentials or special privileges are required.

## Business Impact
- **Confidentiality breach:** The `secrets` table :  seeded at startup with the flag (`oldest_user_of_bartender`) :  is fully exfiltrated.
- **Privilege escalation path:** External → internal network → administrator data access without authenticating as `bartender` or knowing the Flask signing key.
- **Access control bypass:** The `/bartender` admin endpoint is reached by forging a valid admin JWT after leaking the signing key.

## Root Cause
The application is split across a PHP frontend and an internal Flask backend:

1. **SSRF smuggling:** PHP validates `$_GET['url']` (last duplicate wins) but forwards the raw query string to Flask, which reads the first `url` value. A `{}`-laden internal URL bypasses PHP's brace denylist while Flask receives it unchanged.
2. **No SSRF protection in Flask:** `is_request_safe()` returns `True` for any IP address, so the headless Chrome crawler visits internal services (`127.0.0.1:5000`).
3. **Format-string SSTI:** `/logs` renders `history_1.format(logify=logify)`; subscript names resolve from app.py's module scope, leaking `app.secret_key` via `{logify.__globals__[app].secret_key}`.
4. **JWT trust:** `SECRET_KEY` is used to sign session tokens; possession of it allows forging `is_admin` claims for `/bartender`.

## Attack Vector
1. Submit `url=<internal SSTI payload>&url=<safe internal URL>&name=…&secret=…` to `/bartender.php`. PHP accepts the safe URL; Flask crawls the first (payload) URL.
2. First trip stores the payload URL in SQLite `history`. Second trip makes the crawler render `/logs`; `format()` expands `{logify.__globals__[app].secret_key}` into the `SECRET_KEY`, captured in a PDF served via PHP redirect.
3. Forge HS256 JWT `{username:'bartender', is_admin:true}` with the leaked key.
4. Crawler renders `/bartender?token=<jwt>` → returns the `secrets` list including the flag → exfiltrated via PDF.

## Remediation
| Priority | Action |
|----------|--------|
| Immediate | Reject/normalize duplicate query parameters; do not forward raw query strings to internal services. |
| Immediate | Block private/loopback IPs in Flask's `is_request_safe()` (genuine SSRF protection). |
| Immediate | Never pass attacker-controlled strings to `str.format()` / f-strings used for rendering. |
| Short term | Verify JWT `is_admin` server-side against a trusted store; do not trust client-supplied claims. |
| Short term | Add a read timeout to PHP's internal `curl_exec` and avoid self-curling php -S. |

## Conclusion
This is a classic chain: SSRF smuggling into an internal service, combined with a format-string sink and weak JWT signing, leads to full secret exfiltration. Defense requires input validation at the boundary, SSRF-aware internal clients, safe templating, and server-side authorization.

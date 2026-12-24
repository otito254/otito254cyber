# Offlinea :  WRITEUP.md

## Challenge Details
- **Platform:** Hack The Box
- **Name:** Offlinea
- **Difficulty:** Easy (4.4)
- **XP:** 260
- **Target:** `154.57.164.76:44722` (original `154.57.164.82:35201`)
- **Flag:** `HTB{7a60eb20048aae30ea03ad147671402d}`

## Vulnerability Analysis

### Architecture (from challenge source)
The zip contains two tiers:
- **PHP frontend** (`challenge/service/bartender.php`, `:8000` via php -S): `no_way_trick_me()` validates `$_GET['url']` :  public host, http(s) scheme, no `{`/`}`, `curl_exec` returns 200, host not in private ranges. Then forwards the **raw** `$_SERVER['QUERY_STRING']` to Flask's `/generate` and redirects to `results-<t>.pdf` on success.
- **Flask backend** (`challenge/internal/app.py`, `:5000`, internal only): `is_request_safe()` returns `True` for **any IP address** (no SSRF check). `peek_website()` drives headless Chrome (JS disabled), PDF-prints the page, verifies `current_url == url`, stores the URL in SQLite `history`, writes `results-<timestamp>.pdf`. `/bartender` (flag via `secrets` table) needs JWT `{username:'bartender', is_admin:true}`. `/logs` renders `history_1.format(logify=logify)`. `init_db.py` seeds `secrets` with `('oldest_user_of_bartender', read_flag())`.

### Vulnerable Code

**PHP validation → raw forward (`bartender.php`):**
```php
$urlunsanitized = $_GET['url'];        // LAST duplicate wins
if (!no_way_trick_me($urlunsanitized)) header('location: /pdfs/no_way.pdf');
$t = time();
$final_url = $api_scraper . $_SERVER['QUERY_STRING'] . "&time=" . $t;  // RAW forwarded
```
`$_SERVER['QUERY_STRING']` keeps both `url` values; Werkzeug's `request.args.get('url')` returns the **first**.

**Flask SSRF blind spot (`app.py`):**
```python
def is_request_safe(url, min_ttl=40):
    hostname = urlparse(url).hostname or url
    try:
        ipaddress.ip_address(hostname)
        return True                      # <-- any IP address trusted
    except ValueError:
        pass
    ...
```

**Format-string SSTI (`/logs`, `app.py`):**
```python
history_1 = row_separator.join(history)
log = history_1.format(logify=logify)   # <-- user URL interpolated, then .format()
return render_template("bartender.html", log_data=log)
```

### Root Cause
Three independent flaws chain:

1. **SSRF smuggling past PHP's brace denylist.** Duplicate `url` params split the check (last value, clean) from the forwarded value (first value, attacker-controlled). PHP blocks `{`/`}` in the checked value, but Werkzeug delivers the first raw value to Flask unchanged.
2. **Flask trusts every IP.** `ipaddress.ip_address(hostname)` succeeds for literals like `127.0.0.1` → `True` with no private-range check. The crawler can reach `:5000` internal endpoints.
3. **`str.format()` on attacker-controlled data.** `history_1.format(logify=logify)` :  only `logify` is bound, but subscript expressions resolve names from app.py's module globals (`app`, `os`, `jwt`, …), so `{logify.__globals__[app].secret_key}` expands to the Flask signing key.

### Exploitation Path

**Step 1 :  Inject SSTI payload into `history`.**
Crawler visits:
```
http://127.0.0.1:5000/{logify.__globals__[app].secret_key}
```
Flask returns a 404 page, but `peek_website()` still stores the URL in `history` and writes `results-<t>.pdf`.

**Step 2 :  Leak `SECRET_KEY` via `/logs`.**
Crawler renders `http://127.0.0.1:5000/logs`. `history_1.format(logify=logify)` expands `{logify.__globals__[app].secret_key}` to the actual signing key inside the rendered HTML, which Chrome PDF-prints to `results-<t>.pdf`. PHP redirects us to it → we download and read the key.

**Step 3 :  Forge admin JWT.**
HS256 sign `{username:'bartender', is_admin:true}` with the leaked `SECRET_KEY`.

**Step 4 :  Exfiltrate `/bartender`.**
Crawler renders `http://127.0.0.1:5000/bartender?token=<jwt>`. Response JSON:
```json
{"secrets":[
  {"name":"oldest_user_of_bartender","secret":"HTB{7a60eb20048aae30ea03ad147671402d}"},
  ...
]}
```
PDF-printed and downloaded via PHP redirect → flag recovered.

### ⚠️ Instance-breaking gotcha
php -S (`:8000`) is single-threaded and `curl_exec` has no read timeout. Using `http://127.0.0.1:8000/` (or the challenge's public IP) as PHP's "safe" URL makes php -S curl **itself** from within its own request → deadlocks php -S permanently; every later request hangs. Never target `:8000` / public-ip:self. Use Flask `:5000` via hex IP literal `http://0x7f000001:5000/…` (PHP's `gethostbyname()` returns the literal hex string → not blocked as private; curl connects to `127.0.0.1`).

### Result
```
=== FLAG === HTB{7a60eb20048aae30ea03ad147671402d}
```

## Exploit Script
`/home/scop/Documents/htb-offlinea/exploit.py`

```bash
python3 exploit.py
```
Per-trip client timeout 45s; skips any hung "safe" candidate and retries with the next.

## Remediation
1. Reject or normalize duplicate query parameters before forwarding to internal services.
2. Enforce SSRF protection in Flask `is_request_safe()` :  block private/loopback/link-local IPs.
3. Never pass attacker-controlled data to `str.format()`; escape or use a safe template engine.
4. Verify `is_admin` server-side against a trusted store; don't trust JWT claims at face value.
5. Add a read timeout to PHP's internal `curl_exec` and avoid self-referential requests to php -S.

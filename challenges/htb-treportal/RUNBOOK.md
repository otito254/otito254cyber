# TreaPortal :  RUNBOOK.md

## Challenge Overview
- **Name:** TreaPortal
- **Platform:** Hack The Box
- **Difficulty:** Easy (4.6)
- **Target:** `154.57.164.65:35961` (HTTP)
- **Flag:** `HTB{a547b3b7113c9923a911b9e611f8d7b0}`
- **Zip password:** `hackthebox`

## Vulnerability Summary
**XPath Injection via Array Type Confusion** in `GET /api/user/`.

The route extracts `username` from `req.query` and applies two checks before querying the user database:

1. **403 access control:** `if (typeof username === 'string' && username !== tokenPayload.username)` :  blocks querying other users.
2. **Blacklist:** `looksLikeXPathInjection()` blocks `'`, `;`, `or`, `and`, `)`, `(`, `/`, `doc` via `String.prototype.includes()` (substring match).

Both checks can be bypassed simultaneously by sending **duplicate `?username=` parameters**, which Node's `querystring.parse` (used by Fastify v5) coalesces into an **array**:

- `typeof [] === 'object'` → not `'string'` → 403 check skipped.
- `Array.prototype.includes()` checks **exact element equality**, not substring matching → keywords like `or` with surrounding spaces (`" or "`) don't equal `"or"` → blacklist skipped.
- `Array.prototype.toString()` joins elements with commas → interpolated into the XPath template inside single quotes.

## Exploitation
Send duplicate `?username=` parameters:
- Element 1: `attacker` :  sits inside the XPath string literal (comma-joined, no quote).
- Element 2: `' or '1'='1` :  the leading `'` closes the template's opening quote; `or '1'='1'` is always true.

Resulting XPath:
```
//user[username='attacker, ' or '1'='1']
```
This evaluates to `(username = 'attacker, ') OR ('1' = '1')` → `true` → matches **all users**. `xpath.select1` returns the first match in document order: **admin** (id=1), whose `flag` field contains the flag.

## Exploit Script
`/home/scop/Documents/htb-treportal/exploit.py`

Run:
```bash
python3 exploit.py
```

## Remediation
1. Validate `username` as a string and reject arrays (explicit type check).
2. Use parameterized XPath queries or escape user input instead of string interpolation.
3. Remove the type-confusion-prone `typeof` check; enforce authorization by comparing the resolved user against the JWT subject.
4. Allowlist allowed characters for usernames rather than a denylist.

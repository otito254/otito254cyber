# TreaPortal :  EXECUTIVE_REPORT.md

## Executive Summary
**Challenge:** TreaPortal (Easy, 4.6) | **Flag:** `HTB{a547b3b7113c9923a911b9e611f8d7b0}`

An attacker with a low-privilege employee account can escalate to read the administrator's confidential data, including the flag, via an XPath injection vulnerability in the user lookup endpoint (`GET /api/user/`). The vulnerability stems from **type confusion** (array vs. string) combined with an ineffective denylist that uses exact-element matching instead of substring matching.

## Business Impact
- **Confidentiality breach:** An authenticated employee can retrieve any user's data, including the administrator's flag and sensitive fields.
- **Privilege escalation path:** Employee → Administrator data access without knowing the admin password or forging JWT tokens.
- **Access control bypass:** The route's cross-user 403 guard is circumvented through JavaScript type coercion.

## Root Cause
The `GET /api/user/` endpoint builds an XPath query by interpolating the `username` query parameter directly into a string:

```js
const node = xpath.select1(`//user[username='${username}']`, doc)
```

Two insufficient protections exist:
1. A `typeof` check that blocks querying other users :  bypassed when `username` is a non-string (array).
2. A denylist (`looksLikeXPathInjection`) using `String.includes()` :  bypassed when input is an array because `Array.includes()` checks exact element equality, not substring presence.

## Attack Vector
1. Register and log in as a normal employee (no special privileges required).
2. Send duplicate `?username=` parameters to create a JavaScript array (e.g., `?username=attacker&username=' or '1'='1`).
3. The array bypasses both the 403 check (`typeof [] === 'object'`) and the denylist (no element exactly matches blocked patterns).
4. Array `toString()` joins elements with commas, producing an XPath that evaluates to `true` for all users.
5. `xpath.select1` returns the first match :  the administrator account :  exposing the flag.

## Remediation
| Priority | Action |
|----------|--------|
| Immediate | Validate `username` is a string; reject arrays and non-strings with 400. |
| Immediate | Use parameterized/escaped XPath queries instead of string interpolation. |
| Short term | Replace the denylist with an allowlist of permitted username characters. |
| Short term | Enforce authorization by comparing the resolved user's ID against the JWT subject, not via `typeof`. |

## Conclusion
This is a classic injection vulnerability enabled by JavaScript's loose typing. Input validation must occur at the type level (reject arrays) and the value level (escape or parameterize), not rely on denylists with mismatched matching semantics.

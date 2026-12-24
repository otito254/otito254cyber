# Agriweb :  Executive Report

## Engagement Overview
| Item | Detail |
|------|--------|
| Target | AgriWeb Digital Farming Management System v3.2.1 |
| Platform | Hack The Box Challenge :  `154.57.164.78:31005` |
| Category | Secure Coding / Web Application |
| Difficulty | Easy (260 XP) |
| Finding | Prototype Pollution leading to Authentication Bypass |
| Flag | `HTB{pr0totyp3_p0llut10n_t0_4uth_byp4s5}` |
| Status | Solved |

## Business Impact
AgriWeb manages digital farmland operations including greenhouse climate control, irrigation, and power systems. An attacker who bypasses administrative authentication gains full control over all agricultural subsystems :  water, climate, farming, and power grids. In a real-world deployment this would enable:

- Unauthorized modification of irrigation and climate settings, resulting in crop loss
- Disruption of greenhouse operations (emergency shutdown / system reset)
- Complete administrative takeover of the farming management platform
- Potential ransomware-style disruption via "system reset" and "emergency shutdown" functions

## Root Cause
The profile update endpoint (`POST /challenge/api/profile`) merges user-supplied JSON into the stored user profile using a recursive `deepMerge` function in `routes/profile.js`. The function does not sanitize JavaScript reserved prototype keys (`__proto__`, `constructor`, `prototype`). An attacker can supply `__proto__: { isAdmin: true }`, which pollutes `Object.prototype` and causes every user object :  including the attacker's own `req.user` :  to inherit `isAdmin: true`. The `isAdmin` middleware in `app.js` then authorizes access to `/challenge/admin`.

## Attack Vector
1. Register a standard "farmer" account.
2. Authenticate and obtain a session cookie (`auth_token`).
3. Submit a profile update containing `__proto__: { isAdmin: true }`.
4. Access `/challenge/admin` :  the middleware sees `isAdmin: true` via prototype chain and grants entry.
5. Read the flag from the admin dashboard.

## Risk Rating
| Factor | Rating |
|--------|--------|
| Likelihood | High :  unauthenticated users can register and exploit |
| Impact | High :  full administrative control of agricultural systems |
| Overall | **High** |

## Remediation
Filter prototype-pollution keys inside `deepMerge`:
```js
if (key === '__proto__' || key === 'constructor' || key === 'prototype') continue;
```
Additionally, consider freezing `Object.prototype` or using `Object.create(null)` for objects that receive user-controlled merges, and apply input validation/schema enforcement on the profile endpoint.

## Recommendation
Patch the `deepMerge` function immediately and re-test the `/challenge/admin` access path to confirm the bypass is closed. Review all other merge/deep-copy operations in the codebase for the same pattern.
# EXECUTIVE REPORT :  HTB "Powergrid"

**Classification:** Internal :  Management Summary
**Challenge:** Powergrid (Hack The Box, Web, Easy, 260 XP)
**Target:** `http://154.57.164.66:43261/challenge`
**Flag:** `HTB{l3g4cy_db_w1th_crlf_2_pr1v_3sc4l4t10n}`
**Prepared by:** ktito254 · 2026-12-21

---

## 1. Bottom Line Up Front

A self-service registration flaw allowed any unauthenticated visitor to inject newline
characters into the username field. The application wrote that value verbatim into a
line-based user database, creating an extra record with the `admin` role. In effect, any
attacker could mint their own administrator account without credentials.

The vulnerability was patched at the source (strict username allowlist in the authentication
handler, plus defense-in-depth validation in the user-store write path), the service was
restarted, and the challenge verifier released the flag. Post-patch testing confirms the
injection is rejected (`400 Invalid username`) while normal registration still works.

This was an authorized Hack The Box lab challenge; the finding is documented to illustrate
a pattern that matters in any system using line-delimited data stores and client-controlled
roles.

---

## 2. Scope

| Parameter | Value |
|-----------|-------|
| Target | `154.57.164.66:43261` :  PowerGrid management app |
| Components | Express app under `/challenge`; in-browser source editor at `/` |
| Data store | `users.txt` :  `username|sha256(password)|role`, one record per line |
| Test account | None required; registration is self-service |
| Outcome | Admin account created via injection; app patched; flag captured |
| Effort | Reconnaissance, source review, exploit, patch, verification (single session) |

---

## 3. Key Findings

### 3.1 Newline injection in registration (CWE-93 / CRLF Injection, CWE-74)

The `/challenge/api/auth/register` handler takes the client-supplied `username` and passes it
to `addUser()`. The user store is a plain text file written as:

```
${username}|${sha256(password)}|${role}
```

with records joined by `\n`. No validation rejects newline characters. A username such as:

```
poc|<sha256(password)>|admin
poc
```

becomes two records:

```
poc|<sha256(password)>|admin
poc|<sha256(password)>|operator
```

The second line is added by the application itself, so the attacker controls both the
username and the privilege level of the injected record.

### 3.2 Privilege escalation to administrator (CWE-269 / improper privilege management)

Authentication looks up the first record matching the supplied username. The injected `admin`
record is returned, the session is created with `role: "admin"`, and `/dashboard` serves the
administrator panel. No admin credentials were known or guessed.

### 3.3 Root cause

- **Untrusted input reaches a structural delimiter.** The username is written into a
  line- and pipe-delimited format without neutralizing `\n` or `|`.
- **The privilege field is part of the same injectable record.** Role is not assigned from a
  fixed server-side constant that is immune to the input; the record layout lets input
  redefine it.
- **No allowlist or type/format validation** at the registration boundary, and no validation
  in the storage write path as a second line of defense.
- **Implicit trust in the user file** for authorization: the role is read from the same
  attacker-reachable file.

### 3.4 Why the challenge requires a patch

The application exposes `/api/verify`, which returns the flag only when the vulnerability is
no longer reproducible. The exercise is therefore a remediation exercise: exploit to
understand the flaw, patch the running application, restart, and prove the payload is
blocked.

---

## 4. Risk Assessment

| Factor | Rating | Rationale |
|--------|--------|-----------|
| Likelihood | High | Unauthenticated, self-service, no special tooling |
| Impact | High | Full administrative access; ability to inject arbitrary accounts/roles |
| Confidentiality | High | Admin panel exposes grid-wide operational controls |
| Integrity | High | Attacker can alter the user database and escalate privileges |
| Availability | Medium | Not directly impacted in this challenge, but user-store manipulation could disrupt accounts |
| Overall | **Critical** (if production-equivalent) | Unauthenticated admin account creation |

In a production deployment this would warrant an incident response review: treat the user
store as potentially modified, rotate credentials, and audit for unauthorized admin accounts.

---

## 5. Remediation

### 5.1 Immediate (applied)

1. **`routes/auth.js`** :  validate the username against an allowlist
   (`^[A-Za-z0-9._-]{1,64}$`) on both login and register; reject anything else with `400`.
2. **`utils/db.js`** :  defense in depth: reject usernames containing `\r`, `\n`, or `|`, or
   longer than 64 characters, in `addUser()`.
3. Restart the service and verify: `/api/verify` returns the flag; the injection payload
   returns `400 Invalid username`; normal registration returns `200`.

### 5.2 Preventive / hardening

- **Never build structured records by concatenating untrusted input.** Use a real database
  with parameterized queries, or a serializer that escapes/encodes delimiters.
- **Centralize input validation** at the boundary (allowlist for usernames; typed schemas for
  all request fields) and enforce it in the data-access layer as well.
- **Derive authorization from trusted, immutable data.** Do not let user input influence the
  role field; assign roles server-side from a trusted source.
- **Use a memory-hard password KDF** (bcrypt/argon2/scrypt) instead of unsalted SHA-256 for
  password storage.
- **Add regression tests** for CRLF/newline, delimiter, and encoding bypasses in registration
  and login; run them in CI.
- **Log and alert** on registrations with control characters or unusual lengths.
- **Apply the same discipline to all line-based files** (config, allowlists, exports).

---

## 6. Verification and Evidence

| Test | Before patch | After patch |
|------|--------------|-------------|
| `GET /api/verify` | `400` :  "Application vulnerability is not patched." | `200` :  `{"flag":"HTB{...}"}` |
| Register injection payload | `200` :  registration successful | `400` :  "Invalid username" |
| Login as injected admin | `200` :  `"role":"admin"` | N/A (account creation blocked) |
| `/challenge/dashboard` with admin cookie | `200` :  admin panel | N/A |
| Normal registration | `200` | `200` |

Automated end-to-end (`python3 poc_powergrid.py`) against a reverted (unpatched) instance:

```
[*] Exploit account: p0cdcd310
[+] VULNERABLE: newline injection accepted
    admin session established; /dashboard serves the admin panel
[*] Patch: routes/auth.js, utils/db.js
[*] /api/verify -> HTTP 200: {"flag":"HTB{l3g4cy_db_w1th_crlf_2_pr1v_3sc4l4t10n}"}
[+] FLAG: HTB{l3g4cy_db_w1th_crlf_2_pr1v_3sc4l4t10n}
[*] Regression: injection HTTP 400 ("Invalid username")
[*] Regression: normal registration HTTP 200
[+] Regression passed
```

Exit code `0`.

---

## 7. Conclusion

The challenge was solved by identifying a newline injection in the registration username,
using it to create an administrator account, then patching the application and confirming the
payload is blocked. The root cause is trust in a client-controlled value when constructing a
line-delimited record that carries an authorization field. The applied fix is minimal and
targeted, with defense in depth in the write path; the flag was obtained only after the patch
and restart, confirming the success criterion. If this pattern appears in production, treat it
as a critical authentication/authorization defect and review the user store for unauthorized
accounts.
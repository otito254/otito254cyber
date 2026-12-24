# Secure Server :  Executive Report

**Challenge:** Secure Server (Hack The Box, Easy, 260 XP)  
**Target:** `154.57.164.82`  
**Web service:** `154.57.164.82:38295`  
**Assessment date:** 2026-12-21  
**Status:** Remediated and verified  
**Flag:** `HTB{p4tcH3d_tH3_fL4wS!!!}`

---

## 1. Summary

The "Secure Server" lab simulates a small business web application (a game-development studio portfolio) that was compromised. Two chained weaknesses allowed an unauthenticated attacker to achieve remote code execution on the web server as the `www-data` user:

1. **Local File Inclusion (LFI)** in `our-projects.php` :  unsanitized user input passed directly to PHP `include()`.
2. **Log poisoning** :  attacker-controlled data (the `User-Agent` header) written to `/var/log/nginx/access.log`, then executed via the LFI.

Combined, these let an attacker run arbitrary system commands on the server simply by sending two HTTP requests.

---

## 2. Business impact

| Impact | Description |
|--------|-------------|
| **Remote code execution** | Attacker can run arbitrary commands as `www-data`, the web-server user. |
| **Data exposure** | Any file readable by `www-data` can be read (e.g. `/etc/passwd`, application source). |
| **Persistence foothold** | The world-writable SMB share (`//<IP>/app`, guest access) allows dropping web shells for ongoing access. |
| **Lateral movement potential** | From `www-data`, an attacker can enumerate the container and attempt further privilege escalation or pivot to internal services (e.g. the checker on port 35335). |

Although the lab runs inside a container, the same pattern in a production environment would expose the host network, internal services, and sensitive data to full compromise.

---

## 3. Root cause

- **Unsanitized user input in a file operation:** `$_GET["project"]` is passed to `include "../projects/" . $project` with no validation, whitelist, or traversal check.
- **Log-based code injection:** nginx logs the raw `User-Agent` header; PHP `include()` of that log executes the injected code.

The provided `exploit.py` in the challenge archive confirms this was the intended attack path.

---

## 4. Remediation performed

The vulnerable `our-projects.php` was replaced with a hardened version that:

- Strips path traversal via `basename()`.
- Validates filenames against `^[A-Za-z0-9_-]+$`.
- Confirms the resolved path stays inside `projects/` using `realpath()` containment.
- Reads project files with `file_get_contents()` instead of `include()` (no code execution).
- Returns `404 Not Found` for invalid/malicious input (fail closed).
- Escapes echoed output with `htmlspecialchars()` to prevent XSS.

---

## 5. Verification

The lab's automated checker (port 35335) was run after the fix and returned:

```
[+] Vulnerabilities removed
Congratulations, you have successfully completed the challenge!
Flag: HTB{p4tcH3d_tH3_fL4wS!!!}
```

All functional tests (Orion/Ares/Ceres pages, dynamic project loading) continue to pass, confirming the fix does not remove legitimate features.

---

## 6. Recommendations

| Recommendation | Priority |
|----------------|----------|
| Validate and whitelist all user input used in filesystem operations | High |
| Never pass user-controlled data to `include`, `require`, `eval`, or similar | High |
| Log sanitization: do not trust or execute data written to log files | High |
| Remove world-writable shares; restrict SMB to authenticated, least-privilege accounts | Medium |
| Run the web server under a non-privileged, isolated user with no write access to the web root | Medium |
| Add security headers (CSP, X-Content-Type-Options) and output encoding | Medium |

---

## 7. Conclusion

The Secure Server lab was fully remediated. Both the LFI and log-poisoning RCE vectors are closed, the application remains functional, and the challenge flag has been captured. No further action is required for this lab.

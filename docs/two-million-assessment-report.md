# Executive report: HTB TwoMillion

**Engagement**: Authorized penetration-testing practice, Hack The Box lab.
**Scope**: Single Linux host offering a legacy "2 Million" web portal and SSH.
**Authorization**: User-owned HTB lab instance; no production systems involved.

## Executive summary

We fully compromised the target and obtained both user and root flags. The initial foothold did not require a password: an invite-code generator exposed a registration path, after which a broken access-control check let the new low-privileged account grant itself administrator rights. An administrator-only VPN generation feature then passed user input to a shell without validation, yielding remote code execution as the web-server account. Credentials stored in a plaintext `.env` file were reused for SSH, and the kernel was vulnerable to two separate local privilege-escalation flaws, either of which gave root.

## Business impact

This chain maps directly to common enterprise failures:

| Weakness | Real-world impact |
|---|---|
| Registration logic derivable from client-side code | Unauthenticated account creation |
| Missing authorization on an admin settings endpoint | Any user can become an administrator |
| Unsafely constructed shell command | Remote code execution on the web tier |
| Secrets in world-readable application config | Lateral movement to OS accounts |
| Unpatched kernel | Privilege escalation to full system control |

A single unauthenticated user could progress to complete control of the host with no credential guessing.

## Attack path (non-technical)

1. Read the JavaScript on the invite page and reproduce the invite-code generator.
2. Register an account, then call an administrator API that failed to check privileges.
3. Use an admin VPN-generation endpoint to execute a shell command.
4. Read database credentials from the web app's `.env` and reuse them for SSH.
5. Exploit a kernel OverlayFS flaw (and, independently, a glibc loader flaw) for root.

## Evidence of compromise

- User flag: `<redacted>`
- Root flag: `<redacted>`
- HTB confirmed both flags and marked the machine solved.
- Two independent root paths were verified, demonstrating defense-in-depth failure.

## Risk rating

**Critical**: unauthenticated path to remote code execution, followed by reliable privilege escalation.

## Recommendations

1. **Authorize every administrative endpoint server-side.** Never rely on client-side hiding or "admin-only" UI links.
2. **Eliminate shell interpolation.** Use allow-listed parameters and library calls; if a command is unavoidable, pass arguments as an array with strict validation.
3. **Remove secrets from source trees.** Store credentials in a secrets manager with least-privilege file permissions and rotation.
4. **Patch the kernel and glibc.** Both CVE-2023-0386 and CVE-2023-4911 were publicly known; a current baseline would have stopped post-exploitation.
5. **Separate web and system accounts.** The web service account should not be able to read files that authenticate OS users.
6. **Add detection** for unusual admin-settings API calls and shell-spawning child processes from the web server.

## Deliverables

- `Technical-Writeup.md`: full step-by-step reproduction and decision points.
- `PoC.md` and `poc/`: runnable proof-of-concept helpers.

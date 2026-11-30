# PoC: HTB TwoMillion

**Authorized lab use only.** This PoC demonstrates the unauthenticated registration, admin privilege escalation, and command-injection primitive. It does **not** spawn a reverse shell or escalate to root.

## Prerequisites

- HTB VPN connected and the TwoMillion machine running.
- Python 3; no third-party modules.

## Run

```bash
python3 poc/invite_admin.py --target <machine-ip>
```

Expected output (values vary):

```
[*] Invite code: 9V7P1-NPFBN-5QM9J-M3PLW
[+] Registered <redacted>
[+] Authenticated as <redacted>
[+] is_admin response: {"id":13,"username":"...","is_admin":1}
[+] admin/auth: {"message":true}
[+] command injection marker found in vpn/generate response
```

## What the PoC proves

1. The invite code is derivable from two unauthenticated API calls.
2. `/api/v1/admin/settings/update` accepts a privilege change from a normal user.
3. `/api/v1/admin/vpn/generate` executes part of the `username` parameter (marker appears in output).

## Full compromise

The remaining steps (reverse shell, `.env` credential reuse, kernel LPE) are documented in `Technical-Writeup.md`. Root flags were obtained via CVE-2023-0386 and independently via CVE-2023-4911.

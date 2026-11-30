# PoC: HTB Touch

**Authorized lab use only.** This PoC demonstrates the unauthenticated serial leak, default-password login, and the scanner-off condition that produces the kiosk-escape error. It does not perform the RDP session or DLL implant.

## Prerequisites

- HTB VPN connected; Touch machine running.
- Python 3 or `curl` + `python3` for JSON parsing.

## Run

```bash
bash poc/kiosk_escape.sh <machine-ip>
```

Expected output:

```
[*] Serial: <redacted>
[+] Login redirect: /dashboard
[*] Power off: {"success":true,"powered":false}
[+] Scan trigger: {"success":false,"errorCode":"SCN-ERR-4092",...}
```

## What the PoC proves

1. Unauthenticated `/api/status` discloses the device serial.
2. The serial works as the portal password.
3. The dashboard API can disable a critical peripheral.
4. A subsequent scan produces an error with a user-clickable support link. That link is the primitive used to escape kiosk mode.

The remainder (Edge `file://` shell, SYSTEM plugin DLL) is documented in `Technical-Writeup.md`.

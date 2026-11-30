# Executive report: HTB Touch

**Engagement**: Authorized penetration-testing practice, Hack The Box lab.
**Scope**: Single Windows host running a device-management web portal and an airport check-in kiosk exposed over RDP.
**Authorization**: User-owned HTB lab instance.

## Executive summary

We obtained a foothold without credentials and escalated to SYSTEM. The management portal leaked its device serial number through an unauthenticated API, and that serial was the default password. The dashboard then exposed the RDP account password in its own HTML. Once inside the kiosk, a legitimate error path (a failed peripheral scan) opened a full browser, from which a shell was launched. A service plugin directory writable by the kiosk user allowed a malicious DLL to run with SYSTEM privileges and read the root flag.

## Business impact

| Weakness | Real-world impact |
|---|---|
| Unauthenticated device metadata endpoint | Default credentials recoverable remotely |
| Credentials embedded in dashboard HTML | Any dashboard viewer obtains RDP access |
| Kiosk mode broken by an error dialog | Physical/kiosk isolation bypass |
| Writable folder used by a privileged service | Local privilege escalation to SYSTEM |
| Cleartext flag/source data in service-writable paths | Full host compromise |

The chain is realistic: kiosk and appliance deployments often expose management APIs and run privileged services from writable directories.

## Attack path (non-technical)

1. Query an unauthenticated status endpoint for the device serial; use it as the portal password.
2. Read the dashboard source to recover the kiosk user's RDP credentials.
3. Log in over RDP; disable the passport scanner via the portal and trigger a test scan.
4. Click the support link in the resulting error dialog to break out of kiosk mode into a full browser.
5. Open a command prompt from the browser and drop a plugin DLL into a folder monitored by a SYSTEM service.
6. Trigger a service reload; the plugin reads the protected flag file.

## Evidence of compromise

- User flag: `<redacted>`
- Root flag: `<redacted>`
- HTB confirmed both flags and marked the machine solved.

## Risk rating

**Critical**: unauthenticated information disclosure leading to RDP access and SYSTEM compromise.

## Recommendations

1. Never derive authentication secrets from hardware identifiers or ship default passwords.
2. Do not render credentials in HTML, even "masked" with a client-side toggle.
3. Harden kiosk mode: suppress external links in error dialogs and restrict the browser shell.
4. Remove write access to plugin/extension directories from unprivileged accounts; verify code signing before loading plugins.
5. Run privileged services under dedicated accounts with minimal filesystem access.
6. Monitor for new DLLs in service plugin directories and unusual service restarts.

## Deliverables

- `Technical-Writeup.md` and `PoC.md` with a runnable PoC in `poc/`.

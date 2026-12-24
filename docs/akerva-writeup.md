# From an HTML Comment to Root: Akerva Fortress

**Target:** Akerva Fortress (HTB Fortress), isolated lab instance
**Date:** 2026-12-07
**Author:** ktito254
**Classification:** Lab writeup :  flags and credentials withheld

> This is a sanitized writeup for a public/portfolio audience. The eight flag values and the
> recovered account password are intentionally omitted. The full chain was executed and verified
> against a live isolated lab instance; only the values are withheld.

---

## TL;DR

An eight-flag fortress fell to a chain of ordinary misconfigurations. Starting from an HTML
comment, the path ran through a default SNMP community, an HTTP method bypass, a predictable
backup archive, an unvalidated file-read parameter, an exposed Werkzeug debug console, and a
known `sudo` vulnerability. No zero-days, no client interaction, and no guessed credentials:
the application password came from the backup itself. The result was full host compromise and
all eight flags.

---

## 1. Recon

The target exposed SSH, Apache/WordPress on 80, a Werkzeug/Python app on 5000 (HTTP Basic), and
SNMPv2c on UDP/161. The TCP surface was small; the interesting part was what the services said.

The first flag was in the WordPress homepage's HTML source. Always view source, not just the
rendered page.

---

## 2. SNMP with the default community

SNMP answered with the default community `public`. A walk of the process table exposed command
lines, including the backup job's script path and a flag passed as an argument. That single MIB
gave both a secret and the path to the next step.

**Lesson:** SNMP should not be exposed with a default community, and process arguments should
never carry secrets.

---

## 3. The wrong HTTP method

A script under the web root returned 401 for `GET`/`HEAD` but 200 with its full source for
`POST`. The source showed the backup schedule, the save directory, and the archive-naming
convention, plus a flag in a comment.

**Lesson:** an authentication check on one HTTP method is not access control. Test the whole
method matrix.

---

## 4. The predictable backup

The backup job zipped the entire web root every 17 minutes to
`backups/backup_<UTC timestamp>.zip`. The timestamp is derivable from the server uptime and
clock, and the archive could be fetched directly (directory listing was 403, file GET worked).

The archive contained the Flask application source, which embedded the account password as the
plaintext argument to a password hash. That value was both a flag and the account credential.

**Lesson:** predictable file names plus a reachable directory is a full source disclosure. A
secret in source is compromised the moment the backup is reachable. Rotate it; don't just delete
it.

---

## 5. Unauthenticated-ish file read

The Flask app had a `/file` endpoint that took a `filename` parameter and returned the file with
no path validation. With the recovered account credentials, it read the user's flag, `/etc/passwd`,
and a world-readable hidden flag.

**Lesson:** basic auth is not input validation. Validate paths against an allow-list, run the app
as an unprivileged account, and remove arbitrary read from production.

---

## 6. The debug console

The app ran Werkzeug's debug console with `debug=True`. The PIN is derived from machine-specific
values :  username, module, app name, module path, MAC address and machine ID :  all of which were
discoverable from the app or the network. Reconstructing the PIN gave Python code execution as the
application user.

**Lesson:** a debugger PIN is a speed bump, not a control. Disable debug mode and the console
outside development; if a debugger is needed, bind it to localhost and restrict it with a strong
access control.

---

## 7. From app user to root

The host ran `sudo` 1.8.21p2, vulnerable to CVE-2019-18634 (pwfeedback heap overflow). Using the
reference C PoC, compiled statically and delivered over the lab network, the exploit made sudo
re-execute the askpass helper with UID 0. The helper wrote the root flag and a root-only note.

A direct Python port of the pty/payload logic did not reach the overflow on this build; the
reference C PoC did. That is a useful reminder that exploit ports are not always
behavior-preserving, and build-specific offsets matter.

**Lesson:** patch sudo and keep the OS patched. A local foothold plus an outdated core utility
is full host compromise.

---

## 8. The final flag

The root-only note was base64 followed by a Vigenère cipher using a reduced alphabet and a
recoverable key. Decoding it produced a recruiter-style message and the final flag. Custom
encoding is obfuscation, not protection.

---

## 9. What the chain teaches

1. **Secrets in comments and source are public.** Treat client-visible output as hostile.
2. **Default credentials and communities are unpatched-by-convention misconfigurations.** Change
   them, scope them, and monitor for them.
3. **Method restrictions are not access control.** Enforce allow-lists at the edge and in the app.
4. **Predictable backups and directories are a disclosure vector.** Use unpredictable names,
   authentication, and secret scanning; rotate exposed credentials.
5. **Debug consoles are RCE.** Remove them from production; never expose them to a network.
6. **Patch management is a security control.** An outdated `sudo` can undo every app-layer fix.
7. **Defense in depth matters.** The instance had key-only SSH, authenticated file access, a PIN
   on the console, and password-protected sudo :  and it still fell, because each control was
   bypassed or insufficient. Assume any single control can be bypassed and design for it.

---

## 10. Defensive checklist

- [ ] No secrets in source, comments, logs, backups, or process arguments.
- [ ] SNMP disabled on exposed interfaces; SNMPv3 with a restrictive view if required.
- [ ] HTTP method allow-lists at the WAF/reverse proxy and in the application.
- [ ] Unpredictable, authenticated backup storage; backups scanned for secrets.
- [ ] File parameters allow-listed and canonicalized; apps run unprivileged.
- [ ] Debug mode and interactive consoles disabled in all non-development environments.
- [ ] `sudo` and OS packages patched within SLA; least-privilege sudo rules.
- [ ] CI secret scanning, dependency/container scanning, and pre-merge review.
- [ ] Segmentation: 5000/161 not reachable from untrusted zones.
- [ ] Monitoring/alerting for debug-console access, SNMP community use, and anomalous sudo.

---

## 11. Artifact map

- Runbook (step-by-step reproduction): `akerva-runbook.md`
- Executive report: `akerva-assessment-report.md`
- Technical report: `akerva-technical-report.md`
- PoC: `akerva-poc.py` (full chain), with the static `sudo` exploit at `akerva-sudo-exploit.c` and the console driver at `akerva-console.py`
- Private flag and credential record: held in the private workspace, not published

*Flags and credentials are withheld from this public version. The private workspace retains the
verified values and the raw evidence.*
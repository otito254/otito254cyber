# Akerva Fortress :  Executive Assessment Report

**Engagement:** Authorized lab penetration test / CTF fortress solve
**Target:** Akerva Fortress, `<target>` (isolated HTB instance)
**Date:** 2026-12-07
**Prepared by:** ktito254
**Classification:** Confidential :  lab exercise. Do not publish without sanitization.
**Status:** Complete :  all 8 flags captured and root demonstrated.

---

## 1. Executive summary

An authorized, isolated penetration test was performed against the Akerva Fortress, an
eight-flag lab target designed as a graduated challenge. The objective was to determine whether
the estate could be compromised and to document the path. The answer is yes: the entire
environment was taken from an unauthenticated web request to root, and all eight flags were
captured, without exploiting any unknown vulnerability.

The estate fell to a chain of ordinary, well-known mistakes: a secret left in an HTML comment,
a default SNMP community that exposed process command lines, an HTTP method restriction that could
be bypassed with `POST`, predictable backup filenames that exposed application source and a
password, an unvalidated file-read parameter in a Python web app, an exposed Werkzeug debug
console whose PIN could be reconstructed from machine data, and an outdated `sudo` build with a
known local privilege-escalation vulnerability. Each step was verified live; the chain is
reproducible and is documented in the accompanying runbook.

**Overall risk rating: Critical as deployed.** In an isolated lab the risk is contained, but the
finding is that a remote, unauthenticated attacker can reach full host compromise through a short
chain of misconfigurations. If the same stack were exposed to an untrusted network, the expected
outcome would be full host compromise and credential disclosure. The risk is driven by
configuration and patch management, not by exotic exploitation.

**Business impact.** A successful chain of this kind gives an attacker the application user's
data, the ability to read arbitrary files as that user, code execution in the application
process, and :  through the vulnerable `sudo` build :  root on the host. That means full confidentiality,
integrity and availability loss for everything the host can reach, including any credentials or
data stored on it. In a real engagement, the same chain would also be a likely stepping stone
into internal systems. The business impact is not the lab flags; it is the demonstration that
the organization's web and host controls do not stop a determined attacker with a browser and a
few standard tools.

**What went well.** The instance is isolated, SSH is key-only, the file-read endpoint requires
authentication, the debug console is at least PIN-protected, `sudo` requires a password (no
NOPASSWD), and no default application administrator account was found. These are real controls;
they were simply insufficient or bypassed by design flaws.

---

## 2. Scope, authorization and limitations

- **Authorized by:** the lab account owner (HTB Fortress Akerva). This is an isolated, ephemeral
  lab instance, not a production client environment.
- **In scope:** the assigned host `<target>` and the services reachable from the lab VPN
  (22/tcp, 80/tcp, 5000/tcp, 161/udp).
- **Out of scope:** the VPN endpoint, HTB's platform, other lab machines, and any real-world
  third-party systems.
- **Rules:** no denial-of-service, no data exfiltration beyond the flags, no persistence after
  the exercise, and stop at proof of root/flag capture.
- **Limitations:** the instance is a curated challenge with known CVEs and intentionally placed
  secrets. A real engagement would include scoping ambiguity, live change, indirect attack
  paths, and business context. The absence of a vulnerability in this lab does not imply the
  absence of one in a real estate, and vice versa.

---

## 3. Methodology

The assessment followed a standard external-attack lifecycle:

1. **Connectivity gate** :  confirm the VPN tunnel, the interface address, the route, and target
   reachability before scanning.
2. **Discovery** :  full TCP connect scan, service/version detection, and a UDP/161 check.
3. **Enumerate** :  web source review, theme/file enumeration, SNMP walks (system and process MIBs),
   and application route discovery.
4. **Analyze** :  compare exposed behavior against expected configuration; identify information
   disclosure, access-control flaws, debug exposure and patch-level weaknesses.
5. **Exploit** :  only the confirmed path: source comment, SNMP process arguments, HTTP method
   tampering, backup prediction, authenticated file read, debug-console PIN reconstruction, and
   the documented `sudo` vulnerability.
6. **Escalate** :  use the application user's code execution to run the local privilege-escalation
   PoC and confirm root.
7. **Document** :  capture evidence, record flags/credentials in a private file, and produce the
   runbook, reports, PoC and writeups.

Tools: nmap, net-snmp, curl (including HTTP method tampering), Python 3 (PIN computation, console
driver), unzip/grep/base64, and a statically compiled C PoC for the `sudo` vulnerability. No
commercial tooling was required.

---

## 4. Findings summary

| ID | Finding | Severity | Business impact |
|----|---------|----------|-----------------|
| F-01 | Secret/flag disclosed in HTML source comment | Informational | Low in isolation; indicates secrets are treated as non-sensitive |
| F-02 | SNMPv2c default community `public` exposes process table and command lines | Medium | Information disclosure; can reveal file paths, credentials and operational detail |
| F-03 | HTTP method restriction bypass (`POST`) exposes protected script source | Medium | Source disclosure; can reveal logic, paths and secrets |
| F-04 | Predictable backup filenames + application source in backup; secret embedded in source | High | Credential disclosure; attacker gains a valid application account password |
| F-05 | Unvalidated file-read parameter (`/file`) allows arbitrary read as the app user | High | Disclosure of sensitive files; in a privileged deployment, lateral movement |
| F-06 | Werkzeug debug console exposed; PIN reconstructable from machine data | Critical | Unauthenticated (given network access) code execution as the app user |
| F-07 | Outdated `sudo` 1.8.21p2, CVE-2019-18634 local privilege escalation | Critical | Local user → root; full host compromise |
| F-08 | Root-only note protected by a custom, weak encoding | Low | Defense-in-depth failure; not a primary control |

**Overall risk: Critical.** The chain requires no client interaction, no exotic exploit, and no
prior credentials beyond what the backup itself discloses.

---

## 5. Attack chain (plain language)

1. **Look at the source.** The WordPress homepage contained an HTML comment with a flag. This
   established that secrets were left in client-readable files.
2. **Ask the network questions.** SNMP was reachable with the default community. A walk revealed
   the backup script's command line :  including a second flag and the exact path of a web-served
   script.
3. **Use the wrong HTTP method.** The script required authentication for `GET`, but `POST`
   returned the source. That source showed the backup schedule, the save directory, and the
   archive-naming convention.
4. **Guess the backup.** The server uptime gave the boot time; the first backup ran at boot. The
   predictable `backup_YYYYMMDDHHMMSS.zip` name and a direct file download exposed the entire
   web root, including the Flask application source and the `aas` account password embedded in it.
5. **Read files without restriction.** The Flask `/file` endpoint accepted any path and returned
   the file as the app user. This disclosed the user's flag and a hidden flag file.
6. **Exploit the debugger.** The app ran Werkzeug's debug console. Its PIN is derived from
   discoverable values (username, module, app name, module path, MAC address and machine ID).
   Reconstructing the PIN gave code execution as the app user :  a general-purpose foothold.
7. **Escalate locally.** The host ran `sudo` 1.8.21p2, vulnerable to CVE-2019-18634. A crafted
   `pwfeedback` payload corrupted sudo's state and caused it to re-execute the helper as root,
   yielding the root flag and a root-only note.
8. **Decode the note.** The root-only note was base64 followed by a Vigenère cipher using a
   reduced alphabet and a recoverable key. The final flag was recovered.

The chain is deliberately ordinary: no zero-days, no client interaction, and no credentials
that had to be guessed :  the password came from the backup itself.

---

## 6. Remediation plan

| Priority | Finding | Action | Owner | Timeframe | Verification |
|----------|---------|--------|-------|-----------|--------------|
| Immediate | F-06 | Disable debug mode and the Werkzeug console in all non-development environments; if a debugger is required, bind it to localhost and put it behind a strong access control | Application/Platform | 0–7 days | Confirm `/console` returns 404 in production; scan from the network |
| Immediate | F-07 | Patch `sudo` to a fixed release (≥ 1.8.21p2 / ≥ 1.9.5p2 per vendor advisory) and rebuild the image; verify with the vendor advisory and a retest | Systems/DevOps | 0–7 days | `sudo --version`; retest the CVE PoC in a lab |
| Short | F-04 | Stop placing secrets in source; move to a secrets manager; rotate the exposed credential; make backup names unpredictable; restrict `/backups` with authentication and remove it from the web root | Application/DevOps | 1–4 weeks | Secret scan of repositories and backups; directory access test |
| Short | F-05 | Validate and canonicalize file paths against an allow-list; run the app as an unprivileged account; remove the arbitrary read from production | Application | 1–4 weeks | Fuzz the parameter; confirm only intended files are readable |
| Short | F-02 | Disable SNMP on exposed interfaces; if required, use SNMPv3 with strong auth/encryption and a restrictive view; never use `public` | Network/Infrastructure | 1–4 weeks | SNMP probe from outside the management VLAN; configuration review |
| Short | F-03 | Enforce HTTP method allow-lists at the WAF/reverse proxy and in the application; do not rely on Apache auth alone; review script exposure | Application/Platform | 1–4 weeks | Method matrix test; WAF rules in monitor then block |
| Medium | F-08 | Remove custom obfuscation as a control; use proper encryption at rest with key management; restrict root-only files to `0600`/owner | Security/Systems | 1–3 months | Configuration audit; key-management review |
| Medium | F-01 | Treat all client-visible output as public; run a secret-scanning gate in CI; remove comments with secrets; add a pre-release check | Engineering | 1–3 months | CI secret scanning; source review |
| Medium | F-09 (design) | Do not use flags or secrets as credentials; separate identities and secrets; enforce unique passwords per system | Security/Engineering | 1–3 months | Credential review; policy update |

**Verification:** each remediation should be retested with the original exploit path in a
non-production replica. A remediation is complete only when the attack chain no longer reaches
the next stage.

---

## 7. Positive observations

- SSH is key-only; no password SSH exposure was found.
- The file-read endpoint required authentication (basic auth), which slowed unauthenticated access
  even though the underlying flaw was severe.
- The debug console had a PIN (weak, but present) and `sudo` required a password (no NOPASSWD).
- The instance is isolated and ephemeral, which contained the exercise.
- The team identified and verified every stage rather than assuming a writeup; the chain was
  re-executed against the live host.

---

## 8. Conclusion

The Akerva Fortress is a well-designed learning target, and it is also a compact illustration of
how ordinary misconfigurations combine into full compromise. The estate did not need a novel
vulnerability: an information leak, a default community, a method bypass, a predictable backup,
an unvalidated parameter, a debug console and an outdated `sudo` were enough. The correct
response is not to chase individual bugs but to fix the pattern: keep secrets out of source and
backups, enforce least privilege and method allow-lists, disable debug surfaces in production,
patch operating-system components, and treat client-visible output as public.

**Residual risk after the recommended remediation:** Low, assuming the patches and configuration
changes are deployed and verified, and assuming the application is not exposed with a debug
console or default SNMP community. Residual risk before remediation: Critical.

---

## 9. Appendices

- **A. Deliverable index:** this report, the technical report, the runbook, the PoC, the technical
  writeup, the public writeup, and the private flag/credential record.
- **B. Evidence map:** raw scans (`akerva_tcp_full.*`, `akerva_basic.*`), SNMP walks,
  `backup.zip`/`backup_extract/`, `index.html`, console responses and the PoC logs. Full paths in
  `../notes.md` and `../deliverables/`.
- **C. Glossary:** LFI, SNMP, Vigenère, pwfeedback, askpass, reduced alphabet.
- **D. Sanitization note:** this report contains no flags, passwords or tokens. The private
  workspace (`flags-private.md`) holds the recovered values for the record only.
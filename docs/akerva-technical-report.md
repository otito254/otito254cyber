# Akerva Fortress :  Technical Assessment Report

**Engagement:** Authorized lab penetration test / CTF fortress solve
**Target:** Akerva Fortress, `<target>` (isolated HTB instance)
**Date:** 2026-12-07
**Prepared by:** ktito254
**Version:** 1.0
**Classification:** Confidential :  lab exercise. Sanitize before external distribution.
**Companion documents:** `akerva-assessment-report.md`, `akerva-runbook.md`, `poc/`, `writeup/`, `flags-private.md` (0600)

> **Sanitization:** this report contains no flag values, no account passwords and no tokens.
> The recovered values are recorded only in the private file `flags-private.md` (mode 0600).
> All commands are shown with placeholders for secrets.

---

## 1. Executive summary

The assessment confirmed a complete compromise path from an unauthenticated HTTP request to
root on the target. All eight flags were captured. No unknown vulnerability was required; the
chain combined information disclosure, a default SNMP community, an HTTP method restriction
bypass, predictable backups, an unvalidated file-read parameter, an exposed Werkzeug debug
console, and a known `sudo` privilege-escalation flaw.

The overall risk is **Critical as deployed**. The isolated lab environment contained the
exercise, but the finding is that the estate's controls do not stop a determined remote attacker.
See `akerva-assessment-report.md` for the business-facing summary.

---

## 2. Scope, authorization and methodology

**Scope.** The assigned HTB Fortress instance `<target>` and the services reachable from the
lab VPN: 22/tcp, 80/tcp, 5000/tcp, 161/udp.

**Authorization.** The lab account owner authorized testing of the isolated instance. This is not
a production client engagement. No denial-of-service, no data exfiltration beyond the flags, and
no persistence were used.

**Methodology.** Connectivity gate → full TCP discovery → service/version identification → SNMP
enumeration → web source and route review → credential derivation from an exposed backup →
authenticated file read → debug-console PIN reconstruction → local privilege escalation →
evidence capture. Every step was re-executed against the live instance; writeup-derived values
were treated as hypotheses until confirmed.

**Tools.** nmap 7.98, net-snmp (`snmpbulkwalk`, `snmpget`), curl, Python 3 (requests, PIN math,
console driver), unzip/grep/base64, gcc (static C PoC), and the reference CVE-2019-18634 PoC.

**Limitations.** The target is a curated challenge with intentionally placed secrets and known
CVEs. Real engagements add scope ambiguity, live change, indirect paths, business context and
operational constraints. CVSS scores are indicative for a lab exposure and should be recalculated
for the actual deployment.

---

## 3. Target and exposed surface

| Port | Protocol | Service | Version / detail |
|------|----------|---------|------------------|
| 22 | TCP | ssh | OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 (key-only) |
| 80 | TCP | http | Apache 2.4.29, WordPress 5.4-alpha-47225 |
| 5000 | TCP | http | Werkzeug 0.16.0 / Python 2.7.15+ (HTTP Basic) |
| 161 | UDP | snmp | SNMPv2c, community `public` |

Full TCP scan: 957 filtered, 64,575 closed; only 22/80/5000 open. UDP/161 is the only notable
UDP service. The surface is small and entirely explainable.

**Application inventory**

- WordPress site: "Root of the Universe" by @lydericlefebvre & @akerva_fr.
- Flask app (`dev/space_dev.py`): HTTP Basic auth, routes `/`, `/download` (stub), and `/file`
  (arbitrary read). Runs with `debug=True` on port 5000.
- Backup job: `/var/www/html/scripts/backup_every_17minutes.sh`, runs every 1020 s, zips
  `/var/www/html` to `/var/www/html/backups/backup_<UTC timestamp>.zip`.
- A second script, `/opt/check_backup.sh`, is invoked by a root-owned cron job but executes as
  the `aas` user (confirmed via the process table), so it is not a root path.

---

## 4. Detailed findings

### F-01 :  Secret disclosed in HTML source (Informational)

**Description.** The WordPress homepage contains an HTML comment with a flag. The same value is
present in `wp-content/themes/twentyfifteen/header.php`.

**Evidence.**

```bash
curl -sS http://<target>/ -o index.html
grep -o -i 'AKERVA{[^<]*' index.html
```

**Impact.** In this exercise the value is a flag; in a real estate, client-visible comments can
carry internal hostnames, ticket numbers, API keys or other sensitive context. It establishes a
pattern: secrets are not treated as sensitive.

**Remediation.** Remove secrets from comments and source; treat all client-visible output as
public; add CI secret scanning; review theme/core files before deployment.

**Verification.** Source review and a secret-scanning gate; the comment should be absent.

---

### F-02 :  SNMPv2c default community exposes process command lines (Medium)

**Description.** UDP/161 answers SNMPv2c with the default community `public`. A full walk exposes
the system description, interfaces, installed software and the process table, including
`hrSWRunString` command lines.

**Evidence.**

```bash
snmpbulkwalk -v2c -c public -On <target> > snmp_full.txt
snmpbulkwalk -v2c -c public -On <target> .1.3.6.1.2.1.25.4.2.1.4
```

The process table showed the backup job running with its script path and a flag as an argument,
plus the Flask app path. This disclosed a sensitive file path and a second flag.

**Impact.** Information disclosure: file paths, process arguments, operational detail, and
potentially credentials or tokens passed as arguments. In this case it directly accelerated the
chain.

**Remediation.** Disable SNMP on exposed interfaces; if required, use SNMPv3 with strong
authentication/encryption and a restrictive view; never use default communities; do not pass
secrets as process arguments; restrict UDP/161 to management networks.

**Verification.** SNMP probe from an untrusted segment returns no data; configuration review.

---

### F-03 :  HTTP method restriction bypass exposes protected script source (Medium)

**Description.** `/scripts/backup_every_17minutes.sh` returns 401 for `GET`/`HEAD` but 200 with
the full source for `POST`. Other methods return 405. The source includes a flag and the backup
logic.

**Evidence.**

```bash
for m in GET POST PUT DELETE PATCH HEAD OPTIONS TRACE; do
  printf '%-8s ' "$m"
  curl -sS -o /dev/null -w '%{http_code} %{size_download}\n' \
    -X "$m" http://<target>/scripts/backup_every_17minutes.sh
done
curl -sS -X POST http://<target>/scripts/backup_every_17minutes.sh
```

**Impact.** Source disclosure: backup paths, archive naming, script logic, and a secret in a
comment. Source disclosure often becomes credential or logic disclosure.

**Remediation.** Enforce method allow-lists at the WAF/reverse proxy and in the application; do
not rely on a single 401 check; move sensitive scripts out of the web root; review file
permissions and exposure.

**Verification.** Method matrix test returns 403/405 for all but the intended method; WAF rules
in block mode.

---

### F-04 :  Predictable backups and a secret embedded in source (High)

**Description.** The backup job runs every 17 minutes and writes
`/var/www/html/backups/backup_<YYYYMMDDHHMMSS>.zip` containing the entire web root. The
timestamp is predictable from the server clock/uptime, and the directory has no listing but direct
file GET works. The archive contains `dev/space_dev.py`, which embeds the `aas` password as the
plaintext argument to `generate_password_hash`. That value is both flag 4 and the account password.

**Evidence.**

```bash
snmpget -v2c -c public <target> .1.3.6.1.2.1.1.3.0
curl -sS -o backup.zip \
  http://<target>/backups/backup_20261207091142.zip
unzip -l backup.zip
unzip -q backup.zip -d backup_extract
grep -rn 'generate_password_hash' backup_extract/var/www/html/dev/space_dev.py
```

The backup was created at boot (uptime at the time of the walk was ~11:13; the server `Date`
header was 09:23:13 UTC), so the archive name was derived directly. The archive is 22,071,775 bytes.

**Impact.** Credential disclosure: a valid application account and password. It also exposes the
full web root, including source and the other flags. The secret-as-flag design compounds the
issue: the password is the same value as a flag.

**Remediation.** Stop embedding secrets in source; use a secrets manager and inject at runtime;
rotate the exposed credential immediately; use unpredictable archive names (or a managed backup
service); restrict `/backups` with authentication and remove it from the web root; scan backups
for secrets; separate identities from flags.

**Verification.** Attempt to download the backup without authentication; secret scan of the web
root and backups; credential rotation confirmed.

---

### F-05 :  Unvalidated file-read parameter allows arbitrary read as the app user (High)

**Description.** The Flask `/file` route passes the `filename` query parameter directly to
`open()` and returns the contents. It is protected by HTTP Basic auth, but the auth credential is
disclosed by F-04, and the endpoint itself permits any path readable by the `aas` user.

**Evidence.**

```python
@app.route("/file")
@auth.login_required
def file():
    filename = request.args.get('filename')
    with open(filename, 'r') as f:
        return f.read()
```

```bash
curl -sS -u "aas:<password>" \
  'http://<target>:5000/file?filename=/home/aas/flag.txt'
```

**Impact.** Arbitrary file read as the application user: `/etc/passwd`, the user's flag, a
world-readable hidden flag, and any other file the process can read. If the app ran as a
privileged account or could reach internal services, the impact would escalate.

**Remediation.** Remove the arbitrary read from production; if a file endpoint is required, accept
an identifier from an allow-list and resolve it to a fixed directory; canonicalize and reject
traversal (`..`, absolute paths, symlinks); run the app as an unprivileged account with a minimal
filesystem view; add authorization per file.

**Verification.** Fuzz the parameter; confirm only intended files are accessible and traversal is
rejected; review the process's file permissions.

---

### F-06 :  Exposed Werkzeug debug console with a reconstructable PIN (Critical)

**Description.** The Flask app runs with `debug=True` on port 5000. The Werkzeug debugger exposes
`/console`, protected by a PIN. The PIN is derived from `getpass.getuser()`, the module name, the
app name, the module file, `uuid.getnode()` (the MAC address) and the machine ID. All of those
are discoverable from the app, the file-read endpoint, or the network. The PIN was computed and
the console accepted it, giving Python code execution as `aas`.

**Evidence.**

```text
username: aas
modname: flask.app
app name: Flask
modfile: /usr/local/lib/python2.7/dist-packages/flask/app.pyc
MAC (ens33): <mac-address> -> 179077275957046
machine-id: <machine-id>
```

The PIN is computed with the Werkzeug 0.16 algorithm (MD5 over public bits + `cookiesalt`, then
`pinsalt`, first 9 hex digits, grouped 5-4-3). The console flow is `GET /console` (obtain
`SECRET`) → `pinauth` (sets a cookie) → `cmd=...&frm=0&s=SECRET` (execute). A driver is in
`akerva-console.py`.

**Impact.** Remote code execution as the application user, without prior credentials once the PIN
is reconstructed. The console can read files, run commands, and pivot to the local privilege
escalation. The PIN is a speed bump, not a control.

**Remediation.** Disable debug mode and the debugger in every non-development environment; never
expose `/console` to a network; if a debugger is required, bind it to localhost and restrict it
with a strong, per-environment access control; rotate the app's secrets; treat the machine ID and
MAC as sensitive inputs (they are, for PIN derivation); add network segmentation and IDS/IPS
signatures for debugger access.

**Verification.** `/console` returns 404 in production; debug mode off; configuration and network
access review; retest from an untrusted segment.

---

### F-07 :  sudo 1.8.21p2 is vulnerable to CVE-2019-18634 (Critical)

**Description.** The host runs `sudo` 1.8.21p2 (Ubuntu 18.04.3), which is affected by
CVE-2019-18634, a heap overflow in the `pwfeedback` handling. With a crafted input and a pty, an
attacker with the application user's access can corrupt sudo's state and make it re-execute the
askpass helper with UID 0, yielding root. The reference C PoC (`akerva-sudo-exploit.c`) was compiled
statically and executed; it wrote `/tmp/akerva_f7` (flag 7) and `/tmp/akerva_f8` (the root-only note).

**Evidence.**

```bash
sudo --version | head -1
# Sudo version 1.8.21p2
```

The Python port of the PoC did not reach the overflow on this build; the reference C PoC did.
This is a build-specific offset/pty behavior and is documented in the runbook. The exploit used
the `aas` foothold from F-06; it did not require the `sudo` password.

**Impact.** Local privilege escalation from the application user to root: full host compromise,
access to root-only files and processes, and a likely stepping stone to internal systems.

**Remediation.** Patch `sudo` to a fixed release per the vendor advisory (the vulnerability is
fixed in the 1.8.21p2/1.9.5p2 updates; use the current package from the distribution) and rebuild
the image. Verify with the vendor advisory and a retest. Enforce least privilege and avoid
unnecessary sudo rights. Consider a hardened baseline and package signing.

**Verification.** `sudo --version` shows a fixed release; the PoC no longer yields root in a lab
replica; configuration and patch-management review.

---

### F-08 :  Root-only note protected by a custom, weak encoding (Low)

**Description.** `/root/secured_note.md` is root-only, but its protection is a base64 blob followed
by a Vigenère cipher using a reduced alphabet and a recoverable key. Once root was obtained, the
note decoded immediately. The encoding is obfuscation, not encryption.

**Evidence.** Base64 decode produced a ciphertext; Vigenère with key `ILOVESPACE` over the
alphabet `ACDEFGHIKLMNOPRSTUVWY` produced the plaintext message and the final flag.

**Impact.** Low in isolation: the file was already root-only. It matters as a defense-in-depth
failure :  a custom cipher was used in place of proper access control and encryption.

**Remediation.** Remove custom cryptography; use vetted libraries and proper encryption at rest
with key management; restrict root-only files to `0600`/owner; do not rely on obfuscation for
confidentiality.

**Verification.** Configuration review; key-management review; the file should be protected by
permissions and, if confidentiality is required, by encryption with managed keys.

---

## 5. Attack chain (detailed)

1. **Recon.** `nmap -Pn -p- ...` and service detection identified 22/80/5000; UDP/161 answered.
2. **Source disclosure.** `curl /` and `grep` revealed flag 1 in an HTML comment.
3. **SNMP.** `snmpbulkwalk -v2c -c public` exposed the process table; `hrSWRunString` revealed the
   backup script path and flag 2.
4. **Method bypass.** `POST` to the script path returned the source (flag 3), showing the backup
   schedule and save directory.
5. **Backup prediction.** SNMP `hrSystemUptime` plus the server `Date` header gave the boot time;
   the first backup archive name was derived and downloaded. Unzipping exposed `space_dev.py`
   (flag 4 and the `aas` password) and confirmed the earlier flags.
6. **LFI.** With the derived credentials, `/file?filename=/home/aas/flag.txt` returned flag 5.
   The same endpoint read `/etc/passwd` and the world-readable hidden flag (flag 6).
7. **Debug console.** The PIN inputs were collected; the PIN was computed; `pinauth` set the
   cookie; a `cmd` request executed Python as `aas` (flag 6 via the console, and a general
   foothold).
8. **Privilege escalation.** The C PoC for CVE-2019-18634 was compiled statically, served from the
   attack host's tunnel IP, fetched in-target and run. The askpass helper ran as root and wrote
   `/tmp/akerva_f7` (flag 7) and `/tmp/akerva_f8` (the note).
9. **Final decode.** The note was base64-decoded and Vigenère-decrypted (reduced alphabet, key
   `ILOVESPACE`) to flag 8.

The full chain is reproduced in `akerva-runbook.md` and `akerva-poc.py`; the PoC was validated
end-to-end against the live instance (8/8 flags, root confirmed, flags file mode 600).
Flag values are in `flags-private.md` and were submitted through the HTB UI.

---

## 6. Privilege-escalation deep dive

**Vulnerability.** CVE-2019-18634: an integer overflow in sudo's `pwfeedback` handling allows a
local attacker to corrupt memory and, with a crafted pty payload, make sudo re-execute the
askpass helper with elevated privileges. The reference PoC allocates a pty, sets it raw, feeds a
payload with periodic `VKILL` resets and the `TGP_ASKPASS` value at the build-specific offset,
and exploits the resulting state.

**Why the Python port failed.** The Python port reproduced the pty/payload logic but did not reach
the overflow on this build; the reference C PoC did. The likely causes are subtle differences in
the pty setup, the exact offset for the build, or the feedback path. The runbook records this and
treats the C PoC as the reliable artifact. This is a useful lesson: ports of exploits are not
guaranteed to be behavior-preserving, and the reference implementation should be preferred when
the build-specific details matter.

**Execution.** The PoC was compiled with `gcc -O2 -static`, served on the attack host's tunnel IP
(<vpn-ip>:8000), fetched in-target with Python's urllib, and executed as `aas`. The helper
stage wrote the root-owned outputs; the console read them back.

**Defense in depth.** Patch sudo; remove unnecessary sudo rights; run services as unprivileged
accounts; use a chroot/container with a minimal filesystem; monitor for anomalous `sudo`/askpass
behavior; add file-integrity monitoring on `/etc/sudoers`, `sudo` binaries and `/etc/ld.so.preload`.

---

## 7. Defense-in-depth recommendations

**Network / edge**
- Segment the web tier from management and data networks; deny direct access to 5000 and 161 from
  untrusted zones.
- Deploy a WAF with method allow-lists and virtual-patch for known CVEs; log and alert on
  debug-console paths and SNMP community strings.
- Restrict SNMP to management VLANs; prefer SNMPv3.

**Application**
- Disable debug/console in production; run the app behind a production WSGI server, not the
  development server.
- Validate all file parameters against an allow-list; canonicalize paths; run as an unprivileged
  account.
- Move secrets to a secrets manager; remove them from source, backups and process arguments;
  rotate the exposed credential.
- Enforce HTTP method allow-lists and authentication at the application, not just the web server.

**Host / platform**
- Patch `sudo` and the OS; maintain a patch SLAs and a rebuild pipeline.
- Use least privilege; avoid unnecessary sudo rules; consider `sudo` logging and anomaly alerts.
- Restrict file permissions; remove world-readable hidden flags; encrypt sensitive data at rest
  with managed keys.
- File-integrity monitoring for `/etc/sudoers`, sudo binaries, and application directories.

**Process**
- CI secret scanning and pre-merge review; dependency and container scanning.
- Threat modeling for file-read, backup and debug features; secure defaults (debug off).
- Incident-response playbooks that assume web-to-root; logging and retention for SNMP, web and
  sudo.

---

## 8. Appendices

### A. OWASP Top 10 (2021) mapping

| Finding | OWASP category |
|---------|----------------|
| F-01 | A05:2021 Security Misconfiguration (secret in source/output) |
| F-02 | A05:2021 Security Misconfiguration (SNMP) |
| F-03 | A05:2021 Security Misconfiguration / A01:2021 Broken Access Control |
| F-04 | A04:2021 Insecure Design (predictable backups) + A02:2021 Cryptographic Failures (secret in source) |
| F-05 | A01:2021 Broken Access Control / A03:2021 Injection (path) |
| F-06 | A05:2021 Security Misconfiguration (debug) / A08:2021 Software and Data Integrity Failures (debug console) |
| F-07 | A06:2021 Vulnerable and Outdated Components |
| F-08 | A02:2021 Cryptographic Failures (custom encoding) |

### B. MITRE ATT&CK mapping (selected)

| Tactic | Technique | Notes |
|-------|-----------|-------|
| Reconnaissance | T1595.002 :  Active Scanning: Web Scanning | nmap/web enumeration |
| Discovery | T1082 :  System Information Discovery | SNMP/system MIBs |
| Discovery | T1083 :  File and Directory Discovery | backup listing, directory probing |
| Collection | T1552.001 :  Credentials In Files | secret in `space_dev.py` |
| Collection | T1005 :  Data from Local System | LFI `/file` |
| Execution | T1059.004 :  Python | Werkzeug console |
| Privilege Escalation | T1548.003 :  Sudo and Sudo Caching | CVE-2019-18634 |
| Privilege Escalation | T1068 :  Exploitation for Privilege Escalation | sudo overflow |
| Defense Evasion | T1601? / T1027 :  Obfuscated Files or Information | base64/Vigenère note |

### C. CIS Controls mapping (selected)

- CIS 3 :  Data Protection: protect data at rest/in transit; secrets management.
- CIS 4 :  Configuration Management: secure configuration, disable debug/services.
- CIS 5 :  Account Management: least privilege, unique credentials, no secret-as-flag.
- CIS 7 :  Continuous Vulnerability Management: patch sudo and OS components.
- CIS 9 :  Email and Web Browser Protections? (not directly applicable; include only if the estate extends to email/web).
- CIS 12 :  Network Infrastructure Management: segmentation, SNMP restrictions.
- CIS 16 :  Application Software Security: secure SDLC, secret scanning, input validation.

### D. Evidence index

| Artifact | Path |
|----------|------|
| Full TCP scan | `../akerva_tcp_full.nmap` / `.xml` / `.gnmap` |
| Service scan | `../akerva_basic.nmap` / `.xml` |
| SNMP full walk | `../snmp_full.txt` |
| SNMP process walk | `../snmp_proc.txt` |
| Backup archive | `../backup.zip` (22,071,775 bytes) |
| Extracted web root | `../backup_extract/` |
| Homepage HTML | `../index.html` |
| Backup script source | `../backup_script.txt` |
| Console driver | `akerva-console.py`, `../akerva-console.py` |
| C PoC source/binary | `akerva-sudo-exploit.c`, `../exploit_c` (static) |
| Private flags/credentials | `flags-private.md` (0600) |
| Working notes | `../notes.md` |

### E. Tool versions

nmap 7.98, net-snmp (snmpbulkwalk/snmpget), curl, Python 3.14 (attack host), gcc 14.2 (static
build), target: Ubuntu 18.04.3, kernel 4.15.0-72, Apache 2.4.29, WordPress 5.4-alpha,
Werkzeug 0.16.0, Python 2.7.15, sudo 1.8.21p2.

### F. Sanitization and retention

- Public copies (`akerva-assessment-report.md`, `akerva-technical-report.md`, the public writeup) contain no flags,
  passwords or tokens.
- `flags-private.md` is mode 0600 and is the single source of truth for recovered values.
- Raw evidence stays in the private workspace; retain per policy and dispose on instance reset.
- The PoC writes flags to a local 0600 file and prints redacted status lines only.

---

## 9. Lessons learned / next tests

1. Always view source and walk the process table; both leaked flags.
2. Method restrictions are not access control; test every HTTP method.
3. Predictable file names and unauthenticated directories are effectively public.
4. Secrets in source are compromised the moment the source is reachable; rotate, don't just delete.
5. Debug consoles are RCE; a PIN is not a security control if the inputs are discoverable.
6. Patch management is a control: a 2019 sudo vulnerability remained on a 2020-era image.
7. Porting exploits can fail on build-specific offsets; keep the reference PoC and verify the
   target's build.
8. For the next engagement, add: AD/identity enumeration, internal service discovery, web
   authentication bypass testing, file-integrity and logging review, and a full
   scope/ROE review.
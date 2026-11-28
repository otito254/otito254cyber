# Security Assessment Report: Host "Cap"

**Classification:** Confidential: Internal Distribution Only
**Assessment type:** Authorized infrastructure penetration test (lab simulation of a corporate Linux host)
**Target:** `10.129.185.215` (HTB "Cap", Easy Linux)
**Assessment date:** 27 November 2026
**Report version:** 1.0
**Prepared by:** Security Assessment Team (agent-assisted)
**Audience:** Executive stakeholders, IT Operations, Security Engineering

---

## 1. Executive Summary

An authorized security assessment was performed against a Linux host hosting an internal "Security Dashboard" web application. The objective was to determine whether an external actor could obtain unauthorized access to the host and its data, and to identify the configuration weaknesses that enabled it.

**Result: the host was fully compromised.** Starting from unauthenticated network access, the assessment team obtained a low-privileged user account and then escalated to full root (administrator) control of the system. Both flag files used to prove compromise were recovered.

The compromise did not require a software exploit in the traditional sense. It was made possible by a chain of four ordinary misconfigurations:

1. An unauthenticated web endpoint allowed retrieval of historical network packet captures.
2. One of those captures contained a user's FTP credentials transmitted in clear text.
3. Those credentials were reused for SSH remote access.
4. The Python interpreter on the host carried a powerful Linux capability (`cap_setuid`) that allowed any user running it to become root.

**Business impact:** any party with network access to this host could have read its data, installed persistent access, moved laterally using the recovered credentials, and operated with full administrative privileges. The same pattern of misconfigurations is common in real environments and is directly relevant to how we build and operate our own systems.

**Overall risk rating: CRITICAL.** Remediation of the four findings below should be treated as urgent. Section 7 provides a prioritized action plan; most items are configuration changes rather than purchases or large projects.

---

## 2. Scope, Authorization and Limitations

### In scope
- The single assigned host `10.129.185.215` and the services it exposes (TCP 21, 22, 80).
- The web application, its endpoints, and any data retrievable through them.
- Local privilege-escalation paths available to a standard user account on the host.

### Authorization
The activity was conducted inside an authorized lab environment for the purpose of security training and control validation. No system outside the assigned target was scanned or accessed. No production systems, third-party systems, or user-owned devices were involved.

### Rules of engagement observed
- Reconnaissance was limited to the assigned target.
- No denial-of-service, destructive, or persistence activity was performed.
- Credentials and flags recovered during the exercise are treated as controlled material and are redacted in this report.

### Limitations
- This was a point-in-time assessment of one host. Other systems in the environment were not reviewed.
- Source code of the web application was not provided; conclusions are based on observed external behaviour and host configuration.
- Some services were not present on this instance (for example, no SNMP service was observed on UDP/161), so findings about them are not asserted.

---

## 3. Methodology

The assessment followed a standard phased penetration-testing methodology:

| Phase | Activity |
|---|---|
| Reconnaissance | Network reachability validation, TCP port enumeration, service version detection |
| Enumeration | Web application path discovery, endpoint behaviour mapping, capture file retrieval and analysis |
| Vulnerability analysis | Review of captured traffic for secrets, review of host permissions and capabilities |
| Exploitation | Authentication using recovered credentials, local privilege escalation |
| Post-exploitation | Verification of administrative access, proof-of-compromise capture |
| Reporting | Evidence collection, risk rating, remediation planning |

**Tools used:** Nmap, cURL, Wireshark/tshark, capinfos, strings, OpenVPN (lab access), Paramiko. All commands and outputs were retained in an evidence workspace.

---

## 4. Findings Summary

| ID | Finding | Severity | Business impact |
|---|---|---|---|
| F-01 | Unauthenticated retrieval of network packet captures via web endpoint | **High** | Disclosure of sensitive internal traffic to anyone with network access |
| F-02 | Cleartext credentials in FTP traffic | **High** | Direct account takeover; credentials readable by any observer of the traffic |
| F-03 | Credential reuse between FTP and SSH | **High** | Single stolen password grants remote shell access to the host |
| F-04 | Excessive Linux capability (`cap_setuid`) on Python interpreter | **Critical** | Any local user can obtain full root control of the host |
| F-05 | Unauthenticated information disclosure via `/ip` and `/netstat` endpoints | **Medium** | Leaks internal network layout, interfaces, active connections and process context |
| F-06 | No visible network segregation or monitoring response during the attack chain | **Low / Observational** | Reduced ability to detect and contain a compromise |

---

## 5. Detailed Findings

### F-01: Unauthenticated retrieval of network packet captures

**Severity: High**

**Description.** The web application exposes a "Security Snapshot" feature. Selecting it generates a packet capture and redirects the browser to `/data/<id>`. A corresponding download endpoint, `/download/<id>`, serves the capture file without requiring authentication or an authorization check.

**Evidence.**
- `/capture` returned HTTP 302 with `Location: /data/1`.
- `/data/0` and `/data/1` returned HTTP 200; `/download/0` returned `Content-Disposition: attachment; filename=1.pcap` with a 9,935-byte capture; `/download/1` returned a 24-byte empty capture.
- The capture from ID `0` contained 72 packets, including application-layer FTP and HTTP traffic.

**Impact.** Any unauthenticated party who can reach the web service can enumerate capture IDs and download stored network traffic. Packet captures frequently contain credentials, session tokens, internal addressing, and business data. This is an access-control failure, not a niche vulnerability.

**Remediation.**
- Require authentication and per-object authorization on every endpoint that serves capture files or scan results.
- Store captures outside the web root and serve them through a controlled download handler that checks the requester's permissions.
- Replace sequential numeric IDs with unguessable identifiers, and treat this as defence in depth, not a substitute for authorization.
- Apply retention limits so historical captures are not indefinitely available.

---

### F-02: Cleartext credentials in FTP traffic

**Severity: High**

**Description.** The recovered packet capture contains an FTP session in which a valid username and password are transmitted in the clear, followed by a successful login response.

**Evidence.** The FTP control stream within `/download/0` contained `USER nathan`, `PASS <redacted>`, and `230 Login successful.`

**Impact.** Any party able to observe or retrieve network traffic can recover working credentials. Cleartext protocols also expose all transferred file contents. In a real environment this would apply to any network segment the traffic traverses, including shared infrastructure and monitoring systems.

**Remediation.**
- Disable standard FTP. Use SFTP (SSH File Transfer Protocol) or FTPS with enforced TLS, and disable fallback to cleartext.
- Where FTP-like functionality is required, restrict it to trusted management networks and require certificate-based or multi-factor authentication.
- Rotate the exposed account's password immediately and review all systems where it was used.
- Educate staff that credentials transmitted over cleartext protocols must be considered compromised.

---

### F-03: Credential reuse between FTP and SSH

**Severity: High**

**Description.** The credentials recovered from FTP traffic were also valid for SSH remote access on the same host. A single compromised password therefore granted an interactive shell.

**Evidence.** Authentication as `nathan` over SSH succeeded using the credentials recovered from the pcap, yielding a standard user session (`uid=1001(nathan)`).

**Impact.** Credential reuse turns a single disclosure into broad access. An attacker gains an interactive foothold from which local privilege escalation, lateral movement, and data exfiltration become possible. Reuse across hosts would extend the compromise well beyond this system.

**Remediation.**
- Enforce unique credentials per system and per service; use an enterprise password manager.
- For SSH, disable password authentication and require public-key authentication; add multi-factor authentication for interactive access.
- Implement credential-stuffing detection and rate limiting on authentication services.
- Audit all systems for accounts sharing this password and rotate them.

---

### F-04: Excessive capability (`cap_setuid`) on the Python interpreter

**Severity: Critical**

**Description.** The host's Python 3.8 interpreter carries the `cap_setuid` capability in its effective/inheritable set. This allows any user who can execute the interpreter to change their effective user ID to root, bypassing the normal permission model.

**Evidence.**
- `getcap -r /` returned `/usr/bin/python3.8 = cap_setuid,cap_net_bind_service+eip`.
- Executing `os.setuid(0)` through that interpreter produced `uid=0(root)`, confirming administrative control.
- `sudo -l` offered no authorized commands, confirming that the escalation path did not depend on sudo misconfiguration.

**Impact.** This is a complete local privilege escalation. Any compromised user account, malicious insider, or compromised service account can obtain root. Root access permits disabling security controls, reading all data, installing persistent access, and attacking other systems from a trusted position. Capabilities are often overlooked because file permissions look normal: which makes this particularly dangerous.

**Remediation.**
- Remove the capability immediately: `setcap -r /usr/bin/python3.8`.
- Conduct a full capability audit (`getcap -r /`) across all managed hosts; remove `cap_setuid`, `cap_dac_override`, and `cap_sys_admin` from interpreters, shells, and scripting tools unless explicitly justified and documented.
- Prefer granting narrow capabilities to specific service binaries rather than general-purpose interpreters.
- Add configuration-management enforcement so removed capabilities cannot silently return.
- Monitor for processes spawning a root shell from an interpreter or for unexpected `setuid(0)` behaviour.

---

### F-05: Unauthenticated information disclosure via `/ip` and `/netstat`

**Severity: Medium**

**Description.** Two web endpoints return the raw output of system networking commands to unauthenticated visitors.

**Evidence.** `/ip` returned interface configuration including the host address, netmask, and IPv6 addresses. `/netstat` returned listening ports, active connections, remote addresses, user IDs and process context.

**Impact.** This information accelerates an attacker's reconnaissance: it reveals internal addressing, trust relationships, active sessions, and which services run with which privileges. It is low-effort intelligence that meaningfully shortens the attack chain.

**Remediation.**
- Remove these diagnostic endpoints from the internet-facing application, or place them behind authentication and role-based access control.
- Expose only sanitized, non-sensitive status information to unauthenticated users.
- Ensure application error pages and debug endpoints do not return command output.

---

### F-06: Absence of observed detection and network segregation

**Severity: Low / Observational**

**Description.** During the assessment, the full attack chain: unauthenticated download, credential recovery, SSH login, and privilege escalation: proceeded without any visible blocking or containment response. No SNMP service was observed, and no network-level restriction prevented access to the web application from the assessment host.

**Impact.** Even where prevention fails, timely detection can limit damage. The absence of effective alerting or segmentation means a real attacker could operate with little risk of early discovery.

**Remediation.**
- Segment management interfaces and diagnostic applications from general user and guest networks.
- Alert on: downloads of capture or log files, first-time SSH logins from new addresses, use of `cap_setuid` by interpreters, and interpreter processes spawning shells.
- Centrally collect host and application logs with defined retention and an on-call triage process.
- Conduct a purple-team exercise to validate that the new detections actually fire.

---

## 6. Attack Chain (How the Compromise Happened)

1. **Reconnaissance**, Full TCP enumeration identified only three listening services: FTP (21), SSH (22), and HTTP (80).
2. **Web enumeration**, The dashboard exposed `/capture`, `/data/<id>`, `/download/<id>`, `/ip`, and `/netstat`.
3. **Data retrieval**, `/download/0` yielded a packet capture; analysis revealed an FTP login with valid credentials.
4. **Initial access**, The same credentials authenticated successfully over SSH, providing a user shell.
5. **Privilege escalation**, `getcap -r /` identified `cap_setuid` on Python; setting UID 0 produced a root shell.
6. **Proof of compromise**, User and root proof files were recovered. Values are withheld from this report and were submitted through the authorized lab interface.

The chain is notable because **no exploit code was required**. Every step used legitimate functionality configured too permissively.

---

## 7. Prioritized Remediation Plan

| Priority | Action | Owner | Target timeframe |
|---|---|---|---|
| P0, Immediate | Remove `cap_setuid` from `/usr/bin/python3.8` and audit capabilities on all hosts | IT Operations / Security Engineering | 24–48 hours |
| P0, Immediate | Rotate the exposed account password; force reset on any system using it | Identity / IT Operations | 24 hours |
| P1, Urgent | Require authentication and authorization on `/download`, `/data`, `/ip`, `/netstat` | Application Owner | 1 week |
| P1, Urgent | Disable cleartext FTP; migrate to SFTP/FTPS with enforced encryption | Infrastructure | 1–2 weeks |
| P1, Urgent | Disable SSH password authentication; deploy keys and MFA | Security Engineering | 2 weeks |
| P2, Planned | Move stored captures outside the web root; add retention and access logging | Application Owner | 30 days |
| P2, Planned | Segment diagnostic/management services from user networks | Network Engineering | 30–60 days |
| P2, Planned | Deploy detection rules for the behaviours in F-06 and validate them | Security Operations | 30–60 days |
| P3, Continuous | Add capability and permission checks to configuration management and build pipelines | Platform Engineering | Ongoing |

---

## 8. What Was Done Well

- The host exposed a minimal set of services; no broad or unnecessary port surface was observed.
- Sudo was not misconfigured to allow arbitrary command execution by the standard user.
- Standard SUID binaries present were largely expected operating-system defaults.

These controls reduced the available options but were insufficient because the capability misconfiguration and the exposed capture data bypassed them entirely.

---

## 9. Conclusion

The host was compromised from an unauthenticated position through a chain of misconfigurations rather than a single critical software flaw. The highest-priority actions are removing the excessive capability on Python and rotating the exposed credentials. The remaining items close the disclosure and access-control gaps that made the attack possible.

Because these misconfigurations are common across Linux estates, we recommend using this assessment as a case study: audit capabilities and cleartext protocols across the wider environment, not just on this host.

---

## Appendix A: Evidence Index

All evidence is retained in the assessment workspace:

| Artefact | Description |
|---|---|
| `tcp_full.txt`, `udp.txt` | Port enumeration output |
| `root_full.html`, `ip.html`, `netstat.html` | Web application responses |
| `cap0.pcap`, `cap1.pcap` | Retrieved packet captures |
| `user_flag.txt`, `root_flag.txt` | Proof-of-compromise files (restricted) |
| `root_proof.txt` | Root identity verification |
| `ssh_run.py` | Authentication helper used during the assessment |

## Appendix B: Handling of Sensitive Material

The password recovered during the assessment is deliberately **not reproduced** in this report. It should be treated as compromised, rotated immediately, and stored only in the organization's approved secret-management system. Flag values are likewise omitted from this document; they were submitted through the authorized lab interface only.

## Appendix C: Reference Standards

- OWASP Top 10, Broken Access Control, Security Misconfiguration, Sensitive Data Exposure
- MITRE ATT&CK, T1046 (Network Service Discovery), T1078 (Valid Accounts), T1552 (Unsecured Credentials), T1068 (Exploitation for Privilege Escalation), T1548.001 (Setuid/Setgid)
- CIS Benchmarks, Linux host hardening and least-privilege configuration

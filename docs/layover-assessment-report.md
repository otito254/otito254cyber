# Security Assessment Report: Host "Layover"

**Classification:** Confidential: Internal Distribution Only
**Type:** Authorized lab penetration test (Medium Linux) · **Date:** 27 November 2026
**Target:** HTB Layover (`airsnacks`/`international.htb` lab) · **Audience:** Stakeholders, IT Ops, Security Engineering

## Executive Summary
An unauthenticated attacker could pivot from an open passenger Wi-Fi network to full root control of the internal portal host. The chain combined cleartext application credentials, an unpatched CMS RCE, recoverable stored secrets, and a privileged print service. Overall risk: **CRITICAL**.

## Findings
| ID | Finding | Severity | Remediation |
|---|---|---|---|
| LV-01 | Open Wi-Fi with cleartext HTTP login | High | Enforce WPA2/3 and HTTPS-only; rotate leaked credentials |
| LV-02 | Craft CMS 5.9.8 authenticated RCE (CVE-2026-44011) | Critical | Patch to 5.9.18+; restrict control-panel access |
| LV-03 | Secrets in web-root `.env` and decryptable DB blob | High | Move secrets to a vault; rotate key and relay password |
| LV-04 | Root cupsd with world-writable socket (CVE-2026-34990) | Critical | Patch CUPS; restrict socket; run print service unprivileged |
| LV-05 | Jumpbox user has blanket sudo | Medium | Least-privilege sudo with command allowlists |

## Attack Path
RDP to WiFi monitor capture to jenny credentials to Craft RCE as www-data to .env + DB decryption to SSH as aporter to CUPS arbitrary file write to root sudo.

## Prioritized Actions
P0 (24-48h): patch Craft and CUPS; rotate all credentials and the Craft security key.
P1 (1-2 weeks): secure wireless network; remove blanket sudo; move secrets to managed store.
P2 (30 days): add detections for CMS RCE payloads, decrypted-secret access, and root-owned sudoers file creation.

## Sensitive Data
Credentials and flags are withheld; proof was submitted through the authorized lab interface.

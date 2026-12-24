# Wander :  Executive Report

## Summary
A web-managed HP LaserJet-style printer exposed an unauthenticated Printer Job Language (PJL) command interface. An attacker could traverse the printer's virtual filesystem and read arbitrary files, exposing a stored print job that contained both the printer PIN and the challenge flag.

## Risk
- Severity: High
- Confidentiality: High (PIN and job content exposed)
- Integrity: Medium (PJL FS commands could also allow file writes depending on firmware)
- Availability: Low

## Root Cause
The web application forwarded user-supplied PJL commands directly to the printer without validation, and the printer's filesystem driver did not confine `0:/` paths to the intended virtual root. PJL `FSDIRLIST` and `FSUPLOAD` accepted `../` sequences, allowing traversal to the underlying OS filesystem.

## Impact
- Printer PIN (`8214`) recovered, defeating the physical print lock.
- Stored job file `readyjob` disclosed, revealing the challenge flag.
- Any file readable by the printer process could be exfiltrated (e.g., `/etc/passwd`).

## Remediation
1. Disable or restrict the PJL job-control web form; require authentication for printer management.
2. Sanitize and whitelist PJL commands; reject `FS*`, `..`, and absolute paths from untrusted input.
3. Enable firmware-level filesystem sandboxing / path canonicalization in the printer.
4. Audit and remove sensitive data from stored job files; rotate the PIN.
5. Place the printer management interface behind a VPN or internal network only.

## Evidence
- Flag: `HTB{w4lk_4nd_w0nd3r}`
- Recovered file: `/home/default/readyjob`
- PIN (HOLDKEY): `8214`

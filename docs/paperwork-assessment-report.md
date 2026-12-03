# Paperwork: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Linux
**Date:** 3 December 2026
**Target:** HTB Paperwork, `paperwork.htb`, LPD 1515, loopback JetDirect 9100, `/run/paperwork/mgmt.sock`
**Audience:** Stakeholders, IT Operations, Print Services, Security Engineering

## Executive Summary

A document intake portal accepted print jobs over an unauthenticated legacy protocol and copied the job name from the control file into a shell command. Quoting that field produced a shell as the print service account. The portal also published the processor source, which made the flaw immediate rather than speculative, but the flaw was an unquoted interpolation and would have existed without it.

From that shell, the internal printer service on loopback offered arbitrary file read and write relative to its spool. It ran as a second account whose SSH `authorized_keys` file was writable through traversal, which provided interactive host access and the user flag. There was no sudo on this host; privilege escalation came from a root-owned management socket instead.

That socket shared an already-open privileged file descriptor with any unprivileged client that connected immediately after a security event. Triggering a violation caused the daemon to disclose an administrator password inside one of those descriptors. The password was reused for the root account and root SSH login was enabled, so it produced a root shell and the second flag.

Overall risk: **CRITICAL**. Unauthenticated remote code execution, a full filesystem read/write primitive, and a descriptor-based privilege disclosure combined into complete compromise.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| PW-01 | LPD job name interpolated into a shell command (`shell=True`) | Critical | Never build shell commands from protocol fields; pass arguments as a list and validate against a strict pattern |
| PW-02 | Unauthenticated legacy print protocol exposed on a public interface | High | Restrict LPD to trusted hosts, or replace it with an authenticated submission API |
| PW-03 | Portal publishes the processor source | Medium | Source disclosure is not the root cause, but it shortens the path; serve build artefacts from an internal repository |
| PW-04 | JetDirect/PJL accepts path traversal for read and write | Critical | Reject `..` in names, jail paths to the spool, and disable `FSUPLOAD`/`FSDOWNLOAD` outside maintenance |
| PW-05 | Printer service runs as an account with SSH trust material | High | Run it as a locked service account with no home directory and no write access to `~/.ssh` |
| PW-06 | Root daemon passes open privileged file descriptors over `SCM_RIGHTS` to an unprivileged client | Critical | Never hand descriptors across a trust boundary; send audited data with an allowlist, or require authentication on the socket |
| PW-07 | Administrator password reused for the root account | Critical | Unique credentials per account, no reuse between service config and login accounts |
| PW-08 | Root SSH login enabled with a password | High | Disable password and root login on SSH; require keys with `PermitRootLogin prohibit-password` |

## Attack Path

Portal enumeration, processor source download, LPD receive-job with a quoted job name, command execution as `lp`, loopback service discovery, PJL traversal read and write, SSH key injection into the second account, host access and the user flag, `mgmt.sock` connection after an induced security violation, descriptor disclosure, password recovery, root login and the root flag.

## Positive Observations

- The web tier itself had no database, upload or authentication surface to attack; the entire chain ran through the print stack.
- The management socket was `0660` with a restricted group and was not reachable outside the host.
- The JetDirect service was bound to loopback rather than the external interface, which forced a pivot rather than allowing direct access.
- The host had no sudo rules at all.

Those controls reduced the attack surface but did not compensate for the shell interpolation, the traversal, or the descriptor disclosure.

## Prioritized Actions

**P0, 24 to 48 hours:** fix the LPD job-name handling, disable or firewall the LPD service, and stop the management socket from sending descriptors.

**P1, 1 to 2 weeks:** patch the PJL path handling, run the printer service as a locked account, remove the reused administrator password from configuration, and disable root SSH login.

**P2, 30 days:** inventory every legacy protocol still exposed (LPD, PJL, raw 9100, FTP, Telnet), add egress and ingress rules around print infrastructure, and review any code that passes file descriptors between privilege levels.

## Sensitive Data

Credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The target was compromised from an unauthenticated network position to root. The first and last steps are the same class of mistake at different layers: a privileged operation accepted attacker-controlled input without validation. In between, a file-transfer protocol with traversal and a descriptor-passing API turned a print service account into a path across both the account boundary and the privilege boundary.
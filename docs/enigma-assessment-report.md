# Enigma: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Linux
**Date:** 3 December 2026
**Target:** HTB Enigma, `enigma.htb`, `support_001.enigma.htb`, `mail001.enigma.htb`, NFS export `/srv/nfs/onboarding`, loopback OliveTin 1337
**Audience:** Stakeholders, IT Operations, Application Owners, Security Engineering

## Executive Summary

A network file share was readable by any host and contained an onboarding document with a webmail password in clear text. That password opened a mailbox which named a second employee who had reused the same temporary password, and her mailbox contained the support portal administrator login. No exploit was required for any of those three hops.

The support portal ran OpenSTAManager 2.9.8. Its electronic invoice import extracted uploaded ZIP archives using the names stored in the archive, then built a shell command from one of those names. A crafted filename produced a shell as the web user without authentication beyond the administrator login already recovered.

From that shell, the application configuration exposed database credentials in plain text, and the user table contained a password hash weak enough to recover in about twenty seconds. The matching local account password allowed a pivot to the second user, which mattered because only that account could reach an automation service bound to loopback. That service, OliveTin, allowed unauthenticated guests, ran as root, and placed a password argument inside a single-quoted shell string.

Overall risk: **CRITICAL**. Three credential disclosures, two command injection flaws in application code, and a root-run automation service combined into full compromise from an unauthenticated network position.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| EN-01 | NFS export offered to every host, holding a document with a clear-text password | High | Restrict exports to named hosts, use `root_squash`, and keep credentials out of shared documents |
| EN-02 | One temporary onboarding password reused across multiple accounts | High | Issue unique, single-use credentials with forced rotation at first login |
| EN-03 | Support portal administrator credentials sent by email and stored in a mailbox | High | Provision accounts through a managed workflow; never transmit credentials in mail |
| EN-04 | OpenSTAManager 2.9.8 extracts ZIP entries by archive name and passes the name into a shell command (CVE-2025-69212) | Critical | Pass arguments as an array, reject metacharacters on extraction, verify documents out of process, and stage content under generated names |
| EN-05 | Application configuration readable by the web user, containing database credentials | High | Restrict file permissions, move secrets out of the web root, and use a least-privilege database account |
| EN-06 | Account password reused between the application and the operating system, and recoverable from a common word list | High | Enforce unique local passwords with a length floor; never reuse application credentials for host logins |
| EN-07 | OliveTin allows unauthenticated guests and runs as root | High | Require authentication, run as a dedicated account, and never grant the service root |
| EN-08 | OliveTin interpolates a `password`-type argument into a shell command (CVE-2026-27626) | Critical | Execute actions without a shell and pass every argument as a discrete array element; treat field types as presentation only |

## Attack Path

External service enumeration, NFS export table read, credential recovery from the onboarding document (validated against IMAPS), mailbox enumeration, password reuse to a second mailbox, portal administrator login, authenticated ZIP upload to the invoice import plugin, P7M filename command injection to `www-data`, database credential disclosure, hash recovery, `su` to the second local account, loopback access to OliveTin, argument injection in a root action, setuid shell, root flag.

The uid-based packet filter on port 1337 is worth naming: it did not prevent compromise, it only required one additional credential. It shaped the path rather than closing it.

## Positive Observations

- SSH accepted public keys only, which removed password guessing from the external surface.
- The automation service was bound to loopback rather than the external interface, so it was never directly reachable.
- Application passwords were stored as bcrypt rather than as a fast hash or in clear text. The weakness was the password, not the algorithm.
- The NFS export enforced reserved source ports, which blocked unprivileged clients from mounting it during this engagement.
- Over-privileged service design was absent in one place: the web tier ran as an unprivileged account with no write access outside its own tree.

Those controls reduced noise but did not compensate for cleartext credentials in a document, reused passwords, or shell interpolation in two separate applications.

## Prioritized Actions

**P0, 24 to 48 hours:** remove the shell interpolation in the invoice import handler, restrict the NFS export to named hosts, rotate every credential exposed by the share and the mailboxes, and require authentication on OliveTin while removing its root privilege.

**P1, 1 to 2 weeks:** fix the argument handling in the OliveTin backup action, move application secrets out of the web root, enforce unique local passwords, and add a review gate for any code that builds a command string from a filename.

**P2, 30 days:** inventory automation panels and internal admin services reachable from any local account, replace uid-based packet filters with authenticated access control, and add monitoring for document verification processes spawning unexpected children.

## Sensitive Data

Credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The target was compromised from an unauthenticated network position to root. The chain did not depend on a memory corruption bug or an unpatched kernel: it depended on a password written into a shared document, reuse of that password, credentials sent by mail, and two applications that treated filenames and arguments as shell code. Every link is a design decision that can be reversed without changing the software architecture.
# Connected: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Linux
**Date:** 3 December 2026
**Target:** HTB Connected, `connected.htb`, FreePBX 16.0.40.7 on CentOS 7, incron-driven root helper
**Audience:** Stakeholders, IT Operations, Telephony Team, Security Engineering

## Executive Summary

A PBX appliance exposed its administration interface to the internet and ran a FreePBX release with an unauthenticated SQL injection. The flaw was enough to insert a row into the table the application uses to store scheduled jobs. FreePBX later executed that row as the account that owns the application, which wrote a PHP file into the document root and produced a command execution channel without any interaction from a legitimate user.

From that account, the host offered a second path that had nothing to do with the web application. A root-owned helper ran on filenames dropped into a directory the application account could write. The helper carefully verified that the requested hook was signed by a trusted key and that its contents matched the signature, then passed the trigger filename to that hook as a plain argument. The backup hook decoded the argument and concatenated one field into a shell command. Every integrity check passed because the code was genuinely legitimate, and the injected text ran as root.

Overall risk: **CRITICAL**. Unauthenticated remote code execution, a direct path from data to a scheduled command, and a root execution service that validated code but not input.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| CN-01 | Unauthenticated SQL injection in the endpoint module (CVE-2025-57819), FreePBX 16.0.40.7 | Critical | Patch to a fixed release and parameterize the module's queries rather than escaping at the boundary |
| CN-02 | Administration interface reachable from the internet | High | Publish the admin UI only on a management network, and add MFA in front of it |
| CN-03 | Scheduled job table accepts attacker-supplied rows and is executed as code | Critical | Sign or allowlist job definitions, and require an authenticated administrative action to create them |
| CN-04 | Application account can write into the document root | High | Make the deployed tree read-only to the runtime account, or serve it from a separate tier |
| CN-05 | Root helper executes hooks triggered by files in a service-writable directory | High | Make the spool directory root-owned and require an authenticated request rather than a filename |
| CN-06 | Hook signature validated, hook arguments trusted (argument injection in `perform-backup`) | Critical | Allowlist every parameter, never interpolate a decoded field into a shell string, and execute without a shell |
| CN-07 | Root restart script sources a configuration file owned by the service account (`/etc/dahdi/init.conf`) | High | A root process must not source a file that a lower-privileged account can modify |
| CN-08 | Unsupported base platform (CentOS 7, Apache 2.4.6, PHP 7.4.16) | Medium | Plan an appliance upgrade rather than patching around an end-of-life stack |

## Attack Path

Service enumeration, vhost identification from the TLS certificate, version disclosure on the administration page, unauthenticated stacked query through the endpoint module, job insertion, cron execution writing a PHP file into the document root, command execution as the telephony account, enumeration of incron tables, analysis of the root-run hook helper, signed-hook argument injection through the backup hook, root execution and the root flag.

One dead end is worth recording for the asset owner: the legacy incron table that maps restart triggers to root scripts did not fire on this instance, and two separate tests confirmed it. The escalation used the signed-hook service instead. The configuration file that the legacy script would source remains writable by the service account, so the latent path is still present if the table is ever restored.

## Positive Observations

- The helper explicitly documents itself and performs six distinct checks before execution, including a tamper check on its own shared library and a whitelist of signing keys. That is more design care than most privileged helpers receive; the gap was narrow and specific.
- Module signatures and per-file hashes were verified, so editing a hook in place would have been detected.
- SSH was key-only, which removed password guessing from the external surface.
- The application ran as a dedicated service account rather than as a system administrator.
- The vulnerable interface required a hostname, which added a small amount of friction to blind exploitation.

## Prioritized Actions

**P0, 24 to 48 hours:** remove the administration interface from the public internet, patch the FreePBX injection, and rotate every credential stored on the appliance.

**P1, 1 to 2 weeks:** fix the argument handling in the backup hook, make the incron spool directory root-owned, and make the document root read-only to the application account.

**P2, 30 days:** audit every privileged runner on the estate for the same pattern, namely an artifact that is verified followed by an identifier that is interpolated into a command. Move `/etc/dahdi/init.conf` out of the service account's control, and schedule the platform upgrade.

## Sensitive Data

Credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The appliance was compromised from an unauthenticated network position to root, through two independently sufficient design flaws. The first was treating a database row as executable code. The second was treating a verified artifact as a licence to trust its inputs. Neither required a memory corruption bug, and neither would be fixed by hardening the network alone.
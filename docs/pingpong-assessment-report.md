# PingPong: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Insane Windows, two forests
**Date:** 3 December 2026
**Target:** HTB PingPong, `ping.htb` (`dc1`) and `pong.htb` (`dc2`), bidirectional forest trust
**Audience:** Stakeholders, Identity and Access Management, Windows Platform, Security Engineering

## Executive Summary

The engagement began from one low privileged credential in the `ping` forest and ended with Domain Administrator rights in that forest. Nothing in the chain relied on a software vulnerability. Every step used a documented Active Directory feature in a configuration that granted more than its owner intended.

Three separate weaknesses combined. Certificate Services published a template whose issuance policy is linked to a group (ESC13), so a passwordless TGT was available to any enrolled user. A privileged group in the second forest granted `Authenticated Users` the right to add themselves, and a single scope change made it accept a foreign principal, which exposed the password of a group managed service account. The endpoint that ran as that account permitted XML external entities, and its own PowerShell history contained the next credential.

From the second controller the chain reached SQL `sysadmin` through delegation, escalated to `SYSTEM` through impersonation privilege, and then crossed back into the first forest through certificate services: template write access (ESC4) turned a smart card template into an ESC1 template, and a certificate carrying the Administrator SID produced a Domain Administrator TGT.

Overall risk: **CRITICAL**. Three independent control failures each provided a route to domain compromise, and the forest trust allowed a compromise in one forest to be converted into a compromise in the other.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| PP-01 | Certificate template `TemporaryWinRM` carries an issuance policy linked to a security group (ESC13), with no manager approval and no enrollment restriction | High | Treat issuance policies as privilege grants. Remove group links from templates that unprivileged users may enroll, require approval, and restrict enrollment to named principals |
| PP-02 | `gMSA Managers` grants `Authenticated Users` validated write to self-membership (`0x00000100`) | Critical | Remove the ACE. Membership of a group that can read a managed password is equivalent to the credential itself |
| PP-03 | A privileged group in the second forest could be changed to Domain Local and given a foreign member by a low privileged principal, with no monitoring | High | Require approval for `groupType` changes, alert on foreign principals added to privileged groups, and audit cross-trust write access |
| PP-04 | `msDS-ManagedPassword` for a group managed service account was readable across the forest trust by a group whose membership was self-serviceable | Critical | Scope `PrincipalsAllowedToRetrieveManagedPassword` to specific hosts, keep reader groups small and non-self-serviceable, and review cross-forest read paths |
| PP-05 | The JEA endpoint runs in `ConstrainedLanguage` but permits `XmlDocument` external entities, giving a file read as the service account | High | Disable DTD processing on any parser reachable from the endpoint, and run the endpoint as an account with no access to sensitive files or profiles |
| PP-06 | The service account's PowerShell history contained a cleartext credential object for a second account | High | Clear history on service profiles, avoid credentials in interactive commands, and monitor profile paths for credential material |
| PP-07 | `msDS-AllowedToActOnBehalfOfOtherIdentity` on a service account was writable by `IT Service Admins`, and the SQL service account held `SeImpersonatePrivilege` | Critical | Remove write access to delegation attributes from delegated administration groups, and run SQL Server as a virtual account without impersonation rights where the workload allows |
| PP-08 | `CA Managers` could rewrite certificate template attributes and enroll with an arbitrary subject and SID (ESC4 to ESC1) | Critical | Template write access is CA compromise. Restrict `CA Managers`, alert on changes to `msPKI-Certificate-Name-Flag`, and retire templates that combine enrollee supplied subjects with client authentication EKUs |

## Attack Path

Low privileged credential, ESC13 enrollment, passwordless TGT, cross-forest directory read, group scope change, foreign principal seated in `gMSA Managers`, managed password read, AES256 key derivation, TGT as the service account, JEA session, XML entity file read, credential from PowerShell history, WinRM to the second controller, user flag, writable RBCD, S4U2Proxy to a SQL login, SQL `sysadmin`, `xp_cmdshell`, impersonation privilege, `SYSTEM`, local administrator on the second controller, password reset of a pong user seated in ping `CA Managers`, cross-realm referral tickets, ESC4 template rewrite, ESC1 request with the Administrator SID, PKINIT, Domain Administrator, root flag.

## Positive Observations

- NTLM is disabled on the first controller. Password spraying and pass-the-hash were not available, and every authentication had to be Kerberos.
- The second controller was not routable from the attack host, which forced a narrow per-port channel instead of full network access and slowed the engagement.
- The JEA endpoint exposed no custom role functions. Only built in commands were available, which removed the obvious abuse path and left the parser as the remaining surface.
- The certificate request path over RPC rejected tickets minted from across the trust (`invalid_checksum`), which made the final step require a realm native enrollment principal.

These controls reduced speed and changed tooling. They did not prevent compromise, because each was a narrow restriction on an otherwise permissive configuration.

## Prioritized Actions

**P0, 24 to 48 hours:** remove the `Authenticated Users` self-membership ACE from `gMSA Managers`, restrict `CA Managers`, and remove write access to `msDS-AllowedToActOnBehalfOfOtherIdentity` from `IT Service Admins`.

**P1, 1 to 2 weeks:** remove group links from enrollable templates and require approval where a policy is genuinely needed, disable DTD processing on the JEA endpoint, clear service account PowerShell history, and scope gMSA password readers to hosts.

**P2, 30 days:** alert on `groupType` changes and on foreign principals added to privileged groups, review every template that permits enrollee supplied subjects, and audit delegated administration groups for write access to delegation and certificate objects.

## Sensitive Data

Credentials, hashes and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

Both forests were compromised from a single low privileged credential. The chain worked because trust was granted one attribute at a time: a template granted a group link, a group granted self-membership, a scope change granted cross-forest membership, a managed password granted service access, a parser granted file read, a delegation attribute granted SQL privilege, an impersonation right granted `SYSTEM`, and template write access granted the certificate authority. No single step looked like domain compromise. Together they were.
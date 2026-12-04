# DarkZeroReturns: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Hard Windows, two forest Active Directory estate with a Linux edge host
**Date:** 4 December 2026
**Target:** HTB DarkZeroReturns, edge host (`nginx`, campaign application, CI runner), `DARKZERO.EXT` (source forest), `DARKZERO.HTB` (target forest)
**Audience:** Stakeholders, Platform Engineering, Identity and Access Management, Security Engineering

## Executive Summary

A marketing application on the edge of the estate lets an authenticated user supply the campaign message as a parsed template rather than as text. The server compiles whatever tree it is given, so a tree built with the template library's own parser, with one numeric field altered, executes code in the application process. That was the entry point, and the account behind it was the first of several that should not have been holding what it held.

The application account stored the database password in a file in its own home. The database held a reused password for a domain user, and that user reached an internal Git service. The pipeline runner for that service was registered in host mode, so a workflow in a fork, fired by nothing more than a review comment, ran as a domain account on a domain-joined host. The runner kept its Kerberos keytab on disk and had create rights in a delegated organisational unit, which was enough to mint a directory principal whose name matched a local account, and the local `su` implementation accepted it as local `root`.

The second half of the estate was reachable once a Domain Administrator credential was recovered from the same application database. The target forest was still closed, and the reason is the interesting result of this assessment: RC4 is disabled domain wide, so the accepted way to forge a cross-forest ticket fails, and it fails in two different ways that point at the trust key. The route that succeeded forged only a ticket for the home realm and let the home KDC cut a genuine referral, carrying a group from the target forest in the extra SIDs. That group is a member of `Backup Operators` in the target forest, and its identifier sits above the range that SID filtering removes. The target domain controller accepted the ticket, and its Administrator's flag was read with backup semantics.

Overall risk: **CRITICAL**. Seven control failures, one of them a design decision about a template library, chained from an authenticated user on the edge to full read access on both domain controllers.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| DZ-01 | The campaign editor accepts a template syntax tree and compiles it, so a user supplied tree with a poisoned numeric literal executes code in the application process | Critical | Accept template text only, never a pre-parsed tree, and treat the template library version and its input type as a security boundary |
| DZ-02 | The application runs from the service account's home directory with a readable `.env` holding database credentials | High | Move configuration out of the service account's home, keep secrets in a managed store, and run the service under an account with no home content of its own |
| DZ-03 | A user record in the application database reuses the password of a domain account, and that account reaches the internal Git service | High | Enforce credential separation between application data and directory accounts, and monitor for directory authentication using secrets held in application stores |
| DZ-04 | The Git service's pipeline runner is registered in host mode, so a workflow in a fork triggered by a pull request review comment is code execution as a domain account on a domain-joined host | Critical | Require approval for fork workflows, move execution to an unprivileged virtual or container executor, and issue short lived credentials to jobs |
| DZ-05 | The runner keeps a Kerberos keytab on disk and holds create rights in a delegated organisational unit | Critical | Remove keytabs from job hosts, scope object creation to a service that cannot log in interactively, and review every delegation that permits directory writes |
| DZ-06 | A directory principal whose name matches a local account was enough for the local `su` implementation to authorise root, because no explicit per account authorisation exists | Critical | Publish an explicit authorisation list for the local `su` implementation, exclude domain principals that collide with local account names, and monitor for the creation of such principals |
| DZ-07 | A Domain Administrator credential is stored in the application database | Critical | Never store tier zero credentials in application data, separate application and directory trust boundaries, and treat any store holding them as tier zero |
| DZ-08 | A custom group in the trusting forest is a member of `Backup Operators`, and its identifier is above the range SID filtering removes, which allows a forged home realm ticket carrying it to read every file on the domain controller | Critical | Remove well known administrative group nesting, verify SID filtering against the well known groups, and treat `Backup Operators` as tier zero |
| DZ-09 | The same individual administers both the pipeline and the directory, and the pipeline's own administrative credential is the domain's | High | Separate pipeline administration from directory administration, and give the Git service an account with no directory privilege |
| DZ-10 | The trust relationship's key material could not be used for either RC4 or AES ticket forgery, and the resulting failure modes are not documented for the operations team | Medium | Document the estate's cryptographic posture for trusts, including which forgery routes are expected to fail and why, so that a genuine failure is distinguishable from a policy outcome |

## Attack Path

An authenticated user posts a campaign message as a parsed template tree; the poisoned numeric literal executes code as the application account. That account's home directory contains the application and its configuration file, which yields database credentials. The database yields a reused domain password for a user who reaches the internal Git service. A workflow in a repository fork, triggered by a pull request review comment, runs on a host-mode runner and returns the user flag. The runner's on-disk keytab and its create rights in a delegated organisational unit allow a principal named after a local account to be created, and the local `su` implementation grants root. The application database also holds a Domain Administrator password, which yields the source forest: directory replication, the trust object, and the target domain controller's second flag is still out of reach at this point. Forging a ticket with the target forest's trust key fails, first because RC4 is disabled and then because AES keys are salted per domain. Forging a ticket for the home realm only, carrying the target forest's administrative group identifier in the extra SIDs, and then asking the home KDC for the referral and the target KDC for a service ticket, succeeds; the target domain controller issues the ticket and the file is read with backup intent.

## Positive Observations

- Passwords in the application database were stored with bcrypt, not a reversible or fast hash.
- Directory integration required integrity protection, so simple binds were refused outright. This is correct behaviour and it also meant a valid credential was initially reported as an error rather than as success.
- RC4 is disabled domain wide. That policy is what broke the accepted cross-forest ticket forgery route.
- Cross-forest identifier history injection was refused, including after administrative rights were added deliberately to test it. The estate's protection against that mechanism held.
- The edge application issued and required anti-CSRF tokens on its forms.

## Prioritized Actions

**Immediate (this week)**

1. Change the template input type so the campaign editor cannot accept a supplied syntax tree, and restrict the character editor to authenticated owners.
2. Rotate every credential identified in this report: the application database user, the reused domain account, the runner keytab, the affected Domain Administrator, and both forests' trust account secrets.
3. Remove the workflow from the fork, delete the fork and its branches, and close its pull requests.
4. Remove the created directory principal, and review the delegated organisational unit's create rights.

**Short term (30 days)**

5. Move the pipeline runner off host mode, and require approval before any fork workflow executes.
6. Separate pipeline administration from directory administration so one compromised identity cannot hand over the other.
7. Remove well known administrative group nesting, and verify that `Backup Operators` membership is a short, reviewed list.
8. Publish an explicit authorisation list for the local `su` implementation and block principal names that collide with local accounts.

**Medium term (90 days)**

9. Introduce a secret store and remove credentials from application directories and from application databases.
10. Move tier zero credentials out of any store that a web application can reach, and alert on their retrieval.
11. Document the trust cryptographic posture and test the trusted ticket route against it as part of routine assurance.
12. Add detection for the specific steps in this chain: template compilation errors accompanied by process execution, directory authentication using application-held secrets, fork pull request workflows, and the creation of principals matching local account names.

## Sensitive Data

The exercise recovered database credentials, a reused directory credential, a pipeline runner token and keytab, a Domain Administrator credential, both forests' directory service keys, and both flags. All values were held only in the local engagement workspace, were kept out of this report and every public copy, and were not transmitted outside the lab. The recovered values should be treated as compromised and rotated regardless.

## Conclusion

This estate did the two hard things well and lost on the easy ones. Kerberos cipher policy is hardened, integrity protection is required, and cross-forest identifier history injection is refused. Against that, a web application accepted an internal data structure from a user, a service account kept secrets in its own home, a database kept a directory administrator's password, a pipeline ran untrusted code on a domain-joined host, and one group's membership quietly turned a trust into administrative read access.

Nothing in the chain needed a memory corruption bug or an unpatched system. The fix is not another control layer: it is separating the trust boundaries that the estate already knows how to draw, and applying them to the pipeline, the application data and the well known groups that nobody remembers to check.

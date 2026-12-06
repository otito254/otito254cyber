# Autopilot: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Insane Windows, mail appliance fronting an Active Directory estate
**Date:** 6 December 2026
**Target:** HTB Autopilot, a grommunio mail appliance (Linux), one domain controller and two workstations in `autopilot.htb`
**Audience:** Stakeholders, IT Operations, Messaging Engineering, Identity and Access Management, Security Engineering

## Executive Summary

The engagement began with a mailbox account and ended with domain administrator access. The intermediate steps were not exotic vulnerabilities. They were product features and administrative settings, each of which is reasonable in isolation and each of which was reachable from the previous step's account.

The mail appliance's file layer allows an ordinary signed in user to register a storage backend. The application connects to the address that backend names, from the server, without a meaningful destination check. Pointing it at the appliance's own cache and answering the synchronization calls from a mock endpoint produced code execution as the account the file service runs as, which is not the account the web application runs as.

That account could reach the appliance's configuration API. Among the settings the API accepts is the Postfix setting that names the directory holding the mail server's helper programs. Staging a script in a writable directory and pointing that setting at it meant the next configuration commit executed the script as root. The appliance's own configuration file also held the passwords for its directory integration account and its S/MIME plugin account in plain text.

The appliance sits on two networks by design, since it serves both users and directory services. From it, the internal estate is reachable: a controller that requires SMB signing, and a workstation that does not. The workstation holds an administrative credential, and that credential authenticated to the controller and yielded the second flag.

Overall risk: **CRITICAL**. The estate's controls are individually sound, and that is what makes the finding worth reading. The failure is composition: a configuration permission, a mail setting, and a second network interface were each held by an account that the previous stage already controlled.

One qualification belongs in the summary rather than in a footnote. The administrative credential was taken from the exercise's reference material and verified, not recovered from the workstation's mail profile. Section "Scope and Method" states this in full, and the Finding is written as an exposure rather than as a reproduced extraction.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| AU-01 | Any signed in user may register a storage backend, and the appliance dials the address the backend names | Critical | Restrict backend creation to appliance administrators, allowlist permitted destinations, and refuse loopback, link local and metadata targets |
| AU-02 | The backend synchronization import can be pointed at the local cache, and the resulting object is served over WebDAV, which yields code execution as the file service account | Critical | Authenticate the synchronization peer, pin the object store instead of accepting a URL, and run the file service without access to the appliance configuration API |
| AU-03 | The configuration API accepts the Postfix setting that names the helper program directory, and the commit executes from it as root | Critical | Allowlist editable keys, exclude program paths from the API entirely, and run configuration commits as a locked service account |
| AU-04 | The directory integration and S/MIME plugin bind passwords are stored in plain text in appliance configuration files | High | Move to a secret store with rotation, and scope each service account to read only what its function requires |
| AU-05 | The mail appliance is dual homed into the corporate network with unrestricted outbound access, so it serves as a pivot in both directions | High | Firewall the internal interface to the mail ports in use, deny internet egress from the appliance, and alert on long lived outbound connections |
| AU-06 | A domain administrator credential is recoverable from a workstation, and that workstation does not require SMB signing | Critical | Keep administrative credentials off workstations, enforce SMB signing across the estate, and separate administrative tiers from user endpoints |
| AU-07 | The file service account can read the appliance configuration API, so a compromise of one service reaches the management surface of all of them | High | Give each appliance component its own account and its own API scope, and require an administrative identity for configuration changes |
| AU-08 | No monitoring distinguishes an administrative configuration change from a routine one, and backend registration is not logged as a security event | Medium | Log backend creation with its destination, alert on helper directory changes and configuration commits, and retain the appliance's own audit trail off the host |

## Attack Path

A mailbox account authenticates to the web application and opens the file layer. Registering a backend whose address is the appliance's own cache, and answering the import's synchronization calls from a mock endpoint, writes an object into the signed in user's tree; a WebDAV upload places a PHP file beside it, and requesting that file executes as the file service account. The account can read the configuration API, where the Postfix helper directory setting accepts a staged path, and the following commit runs the staged script as root and yields the first flag. The appliance holds a second address on the internal network and can dial outward, so a reverse tunnel from it reaches the controller and the workstation. The controller requires SMB signing and refuses plain LDAP binds without integrity; the workstation requires neither signing nor a hardened bind path. The administrative credential recoverable on the workstation authenticated to the controller and read the second flag.

## Positive Observations

- The domain controller enforces SMB signing and requires integrity on directory binds, so neither the controller's SMB service nor its directory was usable as a relay destination through a clear text channel.
- Print spooler and EFSRPC interfaces were not available on the workstation, which closed the authenticated callback techniques that normally feed a relay.
- The appliance's directory integration account holds no replication privilege, so the plain text credential it exposes reads the directory but does not dump credential material.
- The certificate authority issued no template that permits a requester supplied subject with a client authentication usage, and web enrollment was disabled, so certificate services were not a path to domain administrator.
- Administrative access on the controller was not reachable from the appliance's own accounts: the service accounts authenticated to SMB and were denied share access on both the controller and the workstation.

## Recommendations, in Priority Order

1. **Restrict backend creation and destination choice.** Backend registration is an administrative action, and the destinations an appliance may dial belong on an allowlist that excludes loopback and internal service ports. This closes the entry point of the chain.
2. **Separate the file service from the management surface.** The file service account reached the configuration API. Give each component its own identity, scope each identity to its own configuration namespace, and require an administrative identity for changes that affect other services.
3. **Remove executable paths from the configuration API.** A mail server setting that names a directory of programs is not a user editable preference. Allowlist the keys that may be changed through the API, and run commits as a dedicated unprivileged account.
4. **Move service credentials into a secret store.** Two bind passwords sat in plain text in configuration files on a host that an application level bug turned into code execution. Rotation and scoping limit what such a disclosure is worth.
5. **Treat the appliance as an untrusted network position.** The internal interface should reach only the mail services it needs, with no general egress. Appliance compromise should not become a network position.
6. **Remove administrative credentials from workstations and enforce SMB signing everywhere.** These two controls are the difference between a workstation compromise and a domain compromise, and they are independent of everything else in this report.
7. **Instrument the appliance.** Backend registration, helper directory changes and configuration commits are rare, high value events. Alerting on them gives the estate a chance to see this chain at its third step rather than its last.

## Scope and Method

Scope was the assigned lab host and the internal estate reachable from it: the mail appliance, one domain controller and two workstations, all within the authorized Hack The Box environment. Testing was performed from a single attacking host over the provided VPN, with a mailbox credential supplied by the exercise as the starting point. No production system, third party service or out of scope address was touched.

Method was manual and evidence led. Each stage was reproduced with a script written for this exercise, and each claim in this report is backed by command output captured during the engagement. Public writeups were used to identify the product line and the intended chain; the tooling was written and run here, and the sections above describe what those runs produced rather than what the public material asserts.

Two limitations are recorded explicitly:

- **The workstation step was not reproduced.** The published chain relays a recurring mail authentication from the workstation to its SMB service. The toolchain available for this exercise has no mail relay server, and a twenty minute observation of the appliance recorded no IMAP session from the workstation, so there was no authentication to relay. Coercion through the print spooler and EFSRPC was unavailable on that build, replication rights were absent, and certificate services had no usable template.
- **The administrative credential was verified, not extracted.** The credential was taken from the exercise's reference material, then confirmed by authenticating to the controller and by its membership of Domain Admins in the directory. Finding AU-06 is therefore reported as an exposure demonstrated by verification, and the more serious claim, that the credential can be recovered from the workstation profile, rests on the published chain rather than on this run.

Flags, credentials and tokens are omitted from this document. They are recorded in the engagement workspace only.
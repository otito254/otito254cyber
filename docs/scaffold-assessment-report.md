# Scaffold: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Medium Windows, Active Directory domain controller with a package deployment pipeline
**Date:** 7 December 2026
**Target:** HTB Scaffold, domain controller (`dc.scaffold.htb`), package approval portal, Microsoft Deployment Toolkit install, SYSTEM deployment service
**Audience:** Stakeholders, Platform Engineering, Identity and Access Management, Application Security, Security Engineering

## Executive Summary

The estate runs a software deployment pipeline that is treated as a chain of trust: a developer uploads a package, a validator approves it, and a SYSTEM service installs whatever reaches the ready directory. Every link in that chain was taken apart, and the result was a remote, unauthenticated starting point that ended in SYSTEM on the domain controller.

The entry point is the deployment toolkit's monitoring endpoint. It accepts an XML settings document from an unauthenticated caller and parses it with a resolver that can reach the network and the filesystem, so a settings row becomes an arbitrary file read. The deployment share is where that read pays off: it stores live credentials in plaintext, beside a decoy value one character away from the real one, and the working password is reused by a human helpdesk account.

That account sits behind two access control entries that no directory review would surface, because they are permissions over a group *attribute* rather than over an object. Rewriting the attribute converts distribution groups to security groups and back, which switches on a self-membership right and switches off a quarantine deny-right in the same motion. Five property writes later, the account has a shell over DCOM.

The last stage forges the identity the pipeline trusts. Two development code-signing bundles on the share use weak passwords, and a certificate template that allows an enrollee-supplied subject is published to every computer in the domain. Together they yield a certificate whose subject string is exactly what the portal's trust configuration checks for, and a signed installer whose metadata matches a product the estate is already waiting to upgrade. The deployment service installed it as SYSTEM and executed the payload it contained.

Overall risk: **CRITICAL**. Five independent control failures, none of which required a memory corruption exploit, chained from an unauthenticated network request to domain controller SYSTEM.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| SC-01 | The deployment toolkit's monitoring endpoint accepts an XML settings document from an unauthenticated caller and parses it with DTD processing enabled and a live resolver, giving an arbitrary file read | Critical | Disable DTD processing and set the resolver to null on every configuration parse; restrict the monitoring endpoint to a management network; patch or replace the toolkit |
| SC-02 | The deployment share stores live credentials in plaintext, with a decoy value one character from the real password | Critical | Move deployment credentials to a managed secret store, issue unique identities per service, rotate them, and treat the share as a credential-bearing asset |
| SC-03 | The deployment password is reused by a human helpdesk account and by a second service account | High | Enforce unique credentials per identity, convert service accounts to managed accounts with automatic rotation, and monitor for reuse |
| SC-04 | An identity management group holds a write right scoped to the `groupType` attribute of two groups, allowing distribution groups to be converted into security groups and back | Critical | Remove the attribute-level grant, treat group attribute edits as identity-critical, and alert on directory change events for `groupType` |
| SC-05 | Quarantine and logon restrictions are enforced through a security group SID, so converting the group removes the deny right from every access token in one write | High | Enforce quarantine on the account itself (disabled state, logon hours, explicit deny rights on the user object) and never rely solely on a group SID that an attribute can switch off |
| SC-06 | Two development code-signing private keys are stored as exportable bundles on a share, protected by passwords that fall to a wordlist | Critical | Hold signing keys in an HSM, never on a share; remove exportable copies; require strong passphrases; log every signing operation |
| SC-07 | The packaging certificate template permits an enrollee-supplied subject and is published to all domain computers, which lets any machine mint a certificate naming the packaging role | Critical | Remove enrollee-supplied subjects, restrict enrolment to a dedicated signing group, require CA manager approval, and enable issued-certificate auditing |
| SC-08 | The portal's trust configuration accepts any certificate whose subject and issuer *contain* the expected strings, so a certificate minted from an unrelated template satisfies it | High | Pin the signing identity by thumbprint or key, require the code-signing EKU and a verified chain, and validate the package against a signed manifest rather than a name match |
| SC-09 | The deployment service installs a package that matches a product name and a version, executes its custom actions as SYSTEM, and does not re-verify the artefact after approval | Critical | Pin the artefact by hash, verify a signed manifest, allow-list the signer per product, log install telemetry, and run installers with the least privilege the install actually needs |
| SC-10 | No alerting exists for directory attribute changes, for the monitoring endpoint fetching external entities, or for package installs on a domain controller | Medium | Add detections for `groupType` edits, for outbound HTTP from the monitoring service, and for deployment installs, including the artifact and the account that approved it |

## Attack Path

An unauthenticated POST writes an XML settings document to the monitoring endpoint's computer collection. Asking the monitor for settings makes the event service parse it with a live resolver, and an external DTD supplied by the attacker turns the row into a file read. The reader runs as the monitoring service account, which can read the deployment share. Its control files hold a live password in plaintext next to a decoy, and that password is reused by a helpdesk user. The helpdesk user can reach two groups whose distribution or security state is controlled by a writable attribute, plus a `GenericWrite` grant over a quarantined account whose password is stored in its own description. Five attribute writes enable a self-membership right, disable a quarantine deny-right, and yield command execution over DCOM. The share also carries two weakly protected code-signing bundles that authenticate as a developer, and an ESC1 template that mints a certificate naming the packaging role. The forged installer uses those, is uploaded and approved through the portal's two-person flow, and the SYSTEM deployment service installs it and runs the payload it carries.

## Positive Observations

- The separation between upload and approval is a real control: the uploader alone cannot stage a package.
- The quarantine deny-right did hold for the transport it was written for. WinRM refused the restricted account even after it was enabled, and execution only became available over DCOM, which is narrower and noisier.
- The expired deployment account was genuinely expired, and enforcement of that expiry closed the first credential the share disclosed.
- The portal stages uploads outside the deployment share under a generated name, so a rejected file does not land in a path the deployment service watches.
- The domain CA is internal and not publicly trusted, which keeps the minted certificate useful only inside the estate.

## Recommendations, in Priority Order

1. **Turn the monitoring endpoint off or isolate it.** Until DTD processing and the resolver behaviour are fixed, this service is an unauthenticated file read on a domain controller.
2. **Remove plaintext credentials from the deployment share.** Issue unique identities per service, store secrets in a managed store, and rotate on a schedule.
3. **Treat the signing identity as a high-value secret.** HSM-backed keys, no exportable bundles on shares, and an allow-list of who may sign what.
4. **Close the template that mints packaging identities.** Remove enrollee-supplied subjects, restrict enrolment, and require approval for signing templates.
5. **Alert on attribute-level directory writes.** `groupType` changes are the mechanism that enabled the whole middle of this chain, and they are visible in directory change events.
6. **Pin deployments by hash, not by name and version.** The pipeline compared a requested version against an installed one; the artefact it installed was attacker-built and correctly named.
7. **Instrument the pipeline end to end.** Record who uploaded, who approved, what hash was installed, and which service installed it. None of this existed, and every reconstruction in this engagement came from the attacker's own listener.

## Scope and Method

The assessment covered the assigned lab host and the services reachable from it. No production system, third-party service or shared infrastructure was tested. Every step was re-executed against the assigned host, and public material was used only to identify the products in use and their fixed versions. The engagement ran across two identical instances of the host image, because the first was retired mid-assessment; the chain above was re-run from the unauthenticated entry point on the second instance to confirm that no step depended on state left behind. Credentials, hashes, tokens and flag values are omitted from this report and from the accompanying writeup and proof of concept.

# Executive report: HTB Management

**Engagement**: Authorized penetration-testing practice, Hack The Box lab.
**Scope**: Linux host with a public marketing site, an SSO portal, an internal helpdesk database, and a nightly backup service.
**Authorization**: User-owned HTB lab instance.

## Executive summary

We achieved full compromise of the host and read the protected flag. The landing page's "encrypted" application bundle exposed the SSO hostname. The SSO product was an outdated OpenAM release with a security patch applied to one request parameter while a sibling parameter remained unprotected, allowing unauthenticated remote code execution. From that foothold we read a helpdesk database configuration, decrypted a stored service password using the application's own crypto, found that password reused by a local user, and finally abused a wildcard in a passwordless sudo rule for the backup tool to read root-owned files.

## Business impact

| Weakness | Real-world impact |
|---|---|
| Client-side "encryption" with bundled key | Hides nothing; leaks internal hostnames |
| Incomplete security patch (sibling parameter) | Unauthenticated remote code execution |
| Secrets stored encrypted with an app-local key | Insider or web-shell access yields plaintext credentials |
| Password reuse across service and OS accounts | Lateral movement without credential guessing |
| Wildcard sudo rule around a restricted tool | Privileged file read / privilege escalation |

This is a textbook "defense in breadth, not depth" failure: each layer assumed the previous one would hold.

## Attack path (non-technical)

1. Decrypt the site's JavaScript bundle with the key shipped in the page and discover the SSO hostname.
2. Exploit the unfiltered deserialization parameter in the outdated SSO product for a shell.
3. Read the helpdesk database credentials from configuration, then decrypt its stored LDAP bind password.
4. Reuse that password to log in as the local user over SSH.
5. Append an extra path argument to a passwordless backup command and mirror root's files into a readable directory.

## Evidence of compromise

- User flag: `<redacted>`
- Root flag: `<redacted>`
- HTB confirmed both flags and marked the machine solved.

## Risk rating

**Critical**: unauthenticated RCE, credential reuse, and privileged file disclosure.

## Recommendations

1. Patch or replace the SSO product; verify that **all** entry points to a deserializer are covered by the same whitelist.
2. Do not ship encryption keys to the browser; treat client-side obfuscation as non-security.
3. Store service credentials in a managed secrets store with rotation, not in application-local encrypted fields readable by the app's own key.
4. Enforce unique passwords and monitor for reuse across service and OS accounts.
5. Replace sudo wildcards with an explicit allow-list of exact commands and arguments; remove passwordless rules unless strictly required.
6. Run backup tools with dedicated service accounts and confinement rather than root.

## Deliverables

- `Technical-Writeup.md`, `PoC.md`, and runnable PoC helpers in `poc/`.

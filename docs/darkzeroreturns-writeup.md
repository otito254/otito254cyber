# DarkZeroReturns: Technical Writeup (Public Copy)

**Target:** HTB DarkZeroReturns, Linux edge host and a two forest Active Directory estate (Windows) · **Authorized lab exercise only**
**Chain:** a campaign manager compiles a user supplied Handlebars syntax tree, and building that tree with the library's own parser turns a document format into code execution. The service account behind the app leaves database credentials and a reused user password on disk; that user reaches an internal Gitea, where a workflow triggered by a pull request review runs on a host-mode runner and returns the user flag. A keytab and a delegated OU let the runner's identity mint a principal named `root`, and MIT `ksu` treats that name as local root. The domain admin password recovered from the application database opens the second half of the box: a cross-forest ticket forgery that survives SID filtering, and backup semantics for the final read.

> Public writeups supplied the route. Every step below was re-executed against the assigned lab host. Credentials, tokens and flags are redacted.

## 1. Reconnaissance

Two ports answer: 22 (OpenSSH 9.6p1) and 80 (nginx 1.24.0). Port 80 returns a 302 to a hostname, so the application is name based. The attacking host has no root to edit `/etc/hosts`, so the name is resolved in the client instead, which keeps the `Host` header correct and changes only the address lookup.

The site is a Node/Express campaign manager with registration, login, a character editor and a campaign viewer. The interesting part is the character editor: the field that renders a campaign message does not post a string. It posts a JSON object, and the server hands that object to Handlebars to compile and render.

## 2. From JSON to code execution

Handlebars accepts a pre-parsed syntax tree whenever a caller passes an object instead of template text. Internally the compiler walks that tree and emits JavaScript, and one node type writes its payload straight into the generated source: the numeric literal, whose `value` is concatenated without quotes.

A first attempt at hand-writing a tree that carried a suitable payload returned the application's error page for both the benign and the injected variant. That result is informative rather than disappointing. The compiler expects every node to carry the metadata a real parse produces, including source locations, and a tree assembled by hand is missing it. The fix is to generate the tree with the library's own parser and then modify a single field:

```javascript
const h = require('handlebars');
const ast = h.parse('{{a 1}}');          // a real tree, with the metadata the compiler wants
ast.body[0].params[0].value = "1,<expression>";   // number literal value is emitted unquoted
```

The benign shape renders. The poisoned shape runs, in the process that compiled it:

```
uid=996(darkzero) gid=987(darkzero) groups=987(darkzero)
```

Because a compile error surfaces an error page after the expression has already been evaluated, a page that looks like a failure is not evidence that the payload failed. Out-of-band confirmation is the reliable signal, and it is what turned this step from ambiguous into proven.

## 3. The service account leaves the next credential on disk

`darkzero` is a service account with a nologin shell, so it cannot be used for an interactive session. Its home directory holds the application: `server.js`, `src/`, `node_modules` and a mode-600 `.env` that the account can read. That file carries the MySQL credentials, and the users table carries bcrypt hashes.

The published password for the `josh` account authenticated over SSH, which is worth stating plainly: the database hash was never cracked on this run. Password reuse between an application record and a domain account is the whole step.

`josh` is an ordinary domain user in `DARKZERO.EXT`, holds filesystem rights on the edge host and is a member of the team that administers Gitea.

## 4. A workflow that only a review can start

Gitea 1.25.0 listens on the internal network and is authenticated by SSPI, so a Kerberos ticket for `josh` completes the web login and the REST API answers 500 to everything, which pushes the whole step into the web UI. The route from there is:

1. Fork the campaign repository.
2. In the fork, add a workflow triggered by `pull_request_review_comment`, a trigger that does not require the usual fork approval path.
3. Open a pull request from the fork to the upstream repository.
4. Submit a review comment on that pull request.

The runner is registered in host mode, so the job does not land in a container. It lands as `svc-runner`, a domain account on the edge host, and the user flag is in that account's home directory. Re-firing the trigger needs a fresh pull request; a second review comment on an existing one is not reliable.

The lesson here is a supply chain one. A workflow file in a fork is attacker-controlled content, a review comment is an unremarkable social action, and `runs-on: ubuntu` with host mode means the job is a shell on a domain-joined host.

## 5. A keytab, a delegated OU, and a name

`svc-runner` holds `/etc/gitea-runner/svc-runner.keytab` and a Kerberos ticket. LDAP to the domain controller failed with a misleading error until the cause was found: the client library was canonicalising the LDAP host and asking the KDC for `ldap/localhost`, which does not exist. Disabling that canonicalisation in the client configuration produced a working GSSAPI bind, after which the domain structure was readable, including `OU=GiteaMigration`, the container where this account has create rights.

Inside it, the escalation does not need a bug at all. MIT `ksu` maps a principal name to a local account, and it treats a principal whose name matches the target account as authorised. Minting a domain principal called `root`, and then asking `ksu` for that account, resolves to the local `root`:

```
Account root: authorization for root@<realm> for execution of (null) successful
Changing uid to root (0)
```

The `-e` form of `ksu` on this build fails to resolve its command, so the workable shape is to pipe commands into it. Local root on the edge host is a milestone rather than the finish, because the flag that matters is in the other forest.

## 6. The application database hands over the domain

The same database that had given up `josh` also held the account that administers Gitea domain wide, and it is a Domain Admin. When testing a password against LDAP, the error code carries the verdict: `data 52e` is an invalid credential, while `data 00002028`, a complaint that the connection needs integrity checking, appears only after the password has been accepted. Reading that distinction correctly is the difference between abandoning a valid credential and using it.

With a Domain Admin in the first forest, everything in that forest is available: replication rights for the directory, the trust object, and administrative execution on the domain controller. The other forest is still closed, and getting through it is the interesting part.

## 7. Cross-forest tickets when RC4 is gone

The textbook route is to forge the inter-realm referral ticket with the trust key and list the target forest's group in the extra SIDs. That route has a precondition that this estate removed, and finding out why is the best part of the box.

- Forging with the trust account's **NT hash** failed at the KDC with `KDC_ERR_ETYPE_NOSUPP`. RC4 is disabled here, domain wide, so an RC4 encrypted ticket or session key has nothing to negotiate with.
- Forging with the same account's **AES256** key failed with `KRB_AP_ERR_BAD_INTEGRITY`. AES keys are derived with a salt that includes the object's distinguished name, and the two forests derive their own. Only the NT hash is shared between the two sides of a trust, so when RC4 is removed the salt difference becomes fatal. The trust key is not the account key.
- **SID history injection** on an account in the forest we controlled was refused with `Insufficient access`, and stayed refused after granting FullControl on the domain naming context and after granting the Migrate SID control right explicitly. This estate rejects a SID from the other forest in `sIDHistory`, which is the mechanism that would have short-circuited the rest of the chain.

The route that works does not forge the referral at all. Only the local ticket is forged, and the domain's own KDC is left to cut the referral, because it holds the real trust key:

1. Replicate the local `krbtgt` and take its **AES256** key.
2. Forge a ticket for the **local** realm whose extra SID is the target forest's `InfrastructureAdministrators`. That group is not decorative: in the other forest it is a member of `Backup Operators`, and its relative identifier is above the well-known range that SID filtering removes.
3. Ask the local KDC for `krbtgt/<other forest>` to obtain the referral. The referral is signed with the trust key by the service that owns it, and the forged PAC rides along.
4. Ask the other forest's KDC for `cifs/<dc>`. It decrypts the referral with the trust key it shares, applying SID filtering to our PAC, and issues the service ticket.

The other forest's KDC issued the ticket, which is the proof that the injected SID survived filtering. The hardening that broke the textbook forge is real, but it only moved the forgery one step closer to home.

## 8. Two details that decide whether the last step lands

The service ticket was not usable from the client that requested it. Cache handling differs between libraries, and the impersonation tooling returned `STATUS_MORE_PROCESSING_REQUIRED` against a cache it built itself. Rebuilding the same ticket with the Kerberos client's own tooling produced a cache the SMB layer accepted, at which point the share was readable.

Reading the file is the second detail. `Backup Operators` grants `SeBackupPrivilege` and nothing else about file access, so an ordinary open is still denied by the ACL. The open has to request backup intent, which is what `SeBackupPrivilege` exists for:

```python
FILE_OPEN_FOR_BACKUP_INTENT = 0x00004000
smb.openFile(tree, "Users\\Administrator\\Desktop\\root.txt",
             desiredAccess=0x00120089,
             creationOption=FILE_OPEN_FOR_BACKUP_INTENT | FILE_NON_DIRECTORY_FILE)
```

That returned 34 bytes from the Administrator's desktop.

## 9. Defensive takeaways

- **A document format is not a data format.** Accepting a syntax tree instead of template text moves the trust boundary into the compiler. Validate that the input is a template, or better, do not accept user supplied trees at all.
- **Prove execution out of band.** An error page after a successful evaluation is the normal outcome here. Treat the payload as unproven until something outside the response confirms it.
- **A shell as a service account is not a small foothold.** This one held the database credentials, the application source and a `.env`, and the database held a reused password and a Domain Admin secret.
- **Read the error code before dismissing a credential.** The invalid credential and the integrity-check complaint are different answers and they were one line apart.
- **CI runners are production hosts.** A host-mode runner turns any repository a user can fork into code execution on a domain-joined machine. Fork pull request workflows need approval, a non-host executor, and short lived credentials.
- **Review who can create objects in which container.** The create right inside one delegated OU was enough to mint the principal name that local `ksu` mistook for `root`.
- **`ksu` name collision is a local root primitive.** Treat a domain principal whose name matches a local account as an escalation, and check that every local account has a `sIDHistory` free and explicit `.k5login` or equivalent authorisation.
- **Kerberos hardening changes the attack, it does not remove it.** Disabling RC4 breaks the RC4 forgery and forces attention onto the AES asymmetry of trust keys. The forged **local** ticket plus a real referral achieved the same result, so the durable fix is not the cipher policy: it is trust hygiene, SID filtering verification, and removing well known group nesting such as a custom group inside `Backup Operators`.
- **`Backup Operators` is administrative.** Read access to every file on a domain controller, reached through a trust, should be treated as a domain compromise path and reviewed as one.
- **Keep trust objects and their keys under the same review as domain admins.** Anything that can read a trust object or reset a trust password can choose which forest's tickets are believed.

## Evidence handling

Flags were stored only in the local workspace and were not placed in any public file. No credential or flag value appears in this document. The principals and objects created during the exercise were deleted, the access control entries added to the directory were removed, the workflow trigger, the fork, its branches and its pull requests are noted for the asset owner, and the tooling left on the edge host was removed.

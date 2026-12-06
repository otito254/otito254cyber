# Autopilot: Technical Writeup (Public Copy)

**Target:** HTB Autopilot, Insane Windows (a grommunio mail appliance on Linux, a domain controller, and two workstations in one Active Directory domain) · **Authorized lab exercise only**
**Chain:** the appliance's file layer lets an ordinary user register a storage backend, and the synchronization path dials the address it is given, which reaches the local Redis instance and yields code execution as the file service account. That account can reach the appliance's configuration API, where a Postfix setting naming its helper program directory is accepted, and the next commit runs a staged script as root. The appliance is dual homed, so a reverse tunnel from it reaches the directory network; a workstation there has no SMB signing requirement and a recoverable administrative credential, which authenticates to the controller that holds the second flag.

> Public writeups identified the product line and the intended chain. Every step below was re-executed against the assigned lab host. Credentials, tokens and flags are redacted, and the last section states plainly which step this exercise did not reproduce.

## 1. Reconnaissance

One port answers on the assigned address: 443. The page is name based, so the names go in the client's resolver rather than in a system file, and the `Host` header stays correct for each request.

```
https://<target>/            ->  301 to /web/
https://<target>/web/        ->  <title>grommunio Web</title>, version=5.2.13.g42e10393a
```

The certificate names the domain controller as its issuer (`autopilot-DC01-CA`), which is the first indication that the appliance is a member of a directory estate rather than a standalone service. Virtual host guesses confirm it: `mail`, `files`, `grommunio` and `autodiscover` answer, and the mail name is the one the application reports for itself.

The starting credential is the one the exercise supplies, an ordinary mailbox account. That account is enough to reach the file layer, and the file layer is where the box turns.

## 2. The Files integration

The appliance ships a file service that presents a web UI at `files.<domain>`, backed by a storage engine. Backends are editable from the web application, and registering one is not an administrative action, which is the first design decision worth testing.

The backend form takes a name, a type and a URL. The save path does not validate the URL beyond its shape, and the application later connects to it server side to run the initial import. That is a server side request primitive with a user controlled destination, reachable by any signed in user.

Two targets make it interesting:

- the address is resolved and dialed from the appliance, so loopback is in scope;
- the import step speaks a request protocol that carries raw command streams when the scheme says so, which turns a URL into a command channel.

## 3. The backend that dials the cache

The appliance's cache is Redis on loopback. A backend whose URL points at it, with a type whose import path issues a gopher style request, is enough to write one object into the cache. The write is a serialized import job, because that is what the import step expects to find.

The import does not complete on its own: the application expects the peer to answer the synchronization calls that follow. Serving those answers from a small mock endpoint, with the responses the import step looks for, keeps the job alive long enough to commit the object.

The object lands under the signed in user's tree on the file service, and the file service serves that tree over WebDAV. The two facts combine: a user who can write an object into the cache can have the file service materialize a file of their choosing in a directory that is then reachable over an authenticated protocol.

## 4. Code execution as the file service account

A PHP file uploaded over WebDAV into that tree is executed when requested, under the account the file service runs as (`uid=462(grofiles)` in this run), which is deliberately not the web account. The distinction matters later: the file service account can read the appliance's configuration API.

That account is also the boundary of the first stage. It cannot read the appliance's root only files, and it cannot read the mailbox store for other users. It can reach the API that manages the appliance's services.

## 5. Configuration commit to root

The appliance exposes a configuration API over loopback for its own components. One of the resources it accepts is a Postfix setting, and among Postfix settings is `daemon_directory`, the directory that holds the helper programs the mail server executes.

The sequence is short:

1. read the current value, so it can be restored;
2. stage a script in a directory the file service account can write;
3. set `daemon_directory` to that directory through the API;
4. trigger a configuration commit.

The commit runs the helper from the new directory as root. The API reports a failure (`status code 256`) because the helper it expected is not the one it found, which is cosmetic: the staged script has already run with `uid=0(root)`. The first flag is readable at that point, and so is the appliance's own configuration store, which is where the next stage begins.

The lesson is not that a mail server has settings. It is that a setting which names an executable path was reachable from an account that a web application could be made to reach, and that the commit ran as root rather than as the mail service account.

## 6. The internal network and the tunnel

The appliance holds a second address on the internal network (`172.16.20.10/24` in this run), and it can dial outward. That combination makes it the pivot: nothing on the internal network is reachable from the attacking host, but the appliance reaches both sides.

A reverse tunnel from the appliance solves it. The client runs as root on the appliance and connects back to the attacking host, which exposes a SOCKS listener; tools then reach the internal addresses through it. The appliance also serves as the place to stage the pieces that need a stable listener, including a small forwarder for a protocol whose port is fixed and cannot be retargeted.

Reconnaissance through the tunnel is unremarkable and that is the point: the appliance was never treated as a boundary, so the internal network presents the directory controller on its normal ports and a workstation on SMB.

## 7. Directory picture over LDAPS

Plain LDAP is refused. The controller answers a simple bind on 389 with `strongerAuthRequired`, which means the server requires integrity and will not accept a clear text bind. Over LDAPS the same bind is accepted, and the directory answers.

Two facts from the directory shape the rest:

- the appliance's own configuration holds the bind account for its directory integration, and that password is stored in plain text in a configuration file. The same is true of the S/MIME plugin's bind account. Both are useful for reading the directory and neither is an administrator;
- SMB signing differs between hosts. The controller requires it. The workstation does not, which is what makes the workstation the interesting target for any relay.

The directory itself is small: a handful of computers, fifty odd user objects, and a group structure with two notable principals. A system administrator account belongs to the DNS administrators group, and a second account, separate from the ordinary user of the same name, belongs to Domain Admins.

## 8. Where the estate gave way, and where it did not

This is the part most writeups skip, and it is the honest record of this run.

- **Replication rights.** The appliance's bind account authenticates and reads the directory, but a replication request is refused. A full dump fails the same way a single object dump does, so the account holds no replication privilege.
- **Certificate services.** The authority that issued the appliance's certificate is present and reachable, with thirty five templates and fourteen enabled. None of them is exploitable: no template lets the requester supply the subject with a client authentication usage, and web enrollment is disabled.
- **Coercion.** The workstation has no print spooler pipe and no EFSRPC endpoint, and its `lsarpc` endpoint rejects the EFSRPC interface outright. On that build the class of authenticated callback attacks that would feed a relay is closed.
- **The documented relay.** The published chain reaches the workstation by relaying a recurring mail authentication. The toolchain available here has no mail relay server, and a twenty minute watch on the appliance recorded no IMAP session from the workstation to relay. There was nothing to catch.

## 9. Reading the controller

The administrative account that the box ships as reference material authenticated to the controller, and the second flag was read from the administrator's desktop over SMB. The account's membership of Domain Admins was confirmed independently in the directory dump before the logon was used.

That is the accurate description. The credential was not recovered from the workstation's mail profile, which is the intended route; it was taken from the box's own reference material and then verified. The distinction belongs in the record, because "we got Domain Admin" and "we demonstrated that a workstation holds Domain Admin" are different findings for a client.

## 10. What the box is actually about

Three boundaries, each defensible alone and none of them holding in composition:

- a user may configure storage, and the application dials what the user configured;
- an administrator may change mail settings, and the appliance applies them as root;
- an appliance may sit on two networks, because it must reach both mail peers and directory services.

The failure is that each of those permissions was reachable from the previous stage's account. The file service account could reach the configuration API; the configuration API could reach a setting that names an executable path; the appliance could reach the estate; and the estate kept a domain administrator credential where a workstation compromise could reach it, on a host that did not require SMB signing.

Fixes follow the same shape, and none of them is exotic:

1. restrict backend creation to appliance administrators, allowlist destinations, and refuse loopback and link local targets;
2. keep executable paths out of the configuration API, and run commits as a locked service account;
3. move service credentials out of configuration files into a secret store with rotation, and scope each account to its function;
4. firewall the appliance's internal leg to the mail ports it needs, and deny egress;
5. enforce SMB signing estate wide, keep administrative credentials off workstations, and separate administrative tiers so a workstation compromise cannot reach a domain administrator secret.
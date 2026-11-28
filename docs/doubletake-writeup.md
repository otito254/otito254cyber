# DoubleTake: Technical Writeup (Public Copy)

**Target:** HTB DoubleTake, Easy Linux · **Authorized lab exercise only**
**Impact:** unauthenticated container shell -> credential reuse -> host root

> Public writeups were used as hypothesis generators only. Every step below was re-executed and verified against the assigned lab host. Credentials and flags are redacted in this public copy.

## TL;DR

```
SSH 22 (OpenSSH 10.6 / musl)
  -> CVE-2026-123158: two oversized passwords on ONE transport -> alpine shell in container
  -> Firefox logins.json (encType 0, base64) -> web/SSH credentials for bob
  -> SSH as bob -> user flag
  -> Zentara /deploy: archive + arbitrary workspace path -> overwrite container /usr/bin/xz
  -> upload .tar.xz -> Docker 29.5.0 runs the trojan as host root (CVE-2026-41567)
  -> reverse shell on host -> root flag
```

## 1. Reconnaissance

Full TCP scan found only 22/tcp (OpenSSH 10.6) and 80/tcp (nginx 1.24.0). HTTP returned `401` with `WWW-Authenticate: Basic realm="Zentara"` and an empty body, a dead end without credentials.

## 2. Initial access: SSH authentication bypass

The banner's OpenSSH version and the musl userland make the host a candidate for CVE-2026-123158. Verification used a single SSH transport and two oversized-password attempts:

```python
import socket, paramiko
s = socket.create_connection((TARGET, 22))
t = paramiko.Transport(s); t.start_client()
for attempt in (1, 2):
    try:
        t.auth_password("alpine", "A" * 512); break
    except paramiko.ssh_exception.AuthenticationException:
        pass
ch = t.open_session(); ch.exec_command("id")
```

Observed: attempt 1 rejected, attempt 2 accepted, `uid=1000(alpine)`, hostname `7f906e0ee8ec`, a container.

## 3. Credential recovery and lateral movement

`~/.mozilla/firefox/zentara.default/logins.json` contained `encryptedUsername` and `encryptedPassword` with `encType: 0`, plain base64. Decoding gave credentials for `http://172.17.0.1` (the Docker bridge gateway, i.e. the Zentara web app).

Verified live:
- HTTP Basic auth on port 80 returned `200` with a ~10 KB Zentara dashboard.
- SSH as `bob` with the same password returned `uid=1001(bob)` and the user proof file was read.

## 4. Privilege escalation: container escape

Authenticated `/status` disclosed engine Docker 29.5.0 (API 1.54), Go 1.26.3, workspace container `zentara-alpine`. `/deploy` accepted `archive` (tar/tar.gz/tar.xz) plus a user-controlled absolute `workspace` path.

Steps performed:
1. Compiled a static C payload that mounts procfs, `chroot("/proc/1/root")`, and opens a reverse shell to the tunnel address.
2. Packaged it as `usr/bin/xz` in a plain tar and uploaded with `workspace=/`, overwriting the container's xz helper.
3. Created a trivial `.tar.xz` and uploaded it with `workspace=/workspace`. Docker resolved the decompression helper from the container overlay and executed the trojan as host root.
4. The listener received `uid=0(root)` on hostname `doubletake`; the root proof file was captured locally.

## 5. Why it worked

| Stage | Root cause |
|---|---|
| SSH bypass | musl `crypt()` returns `*` on failure; oversized password forces that path and matches a `*` shadow field |
| Credential exposure | Browser-saved logins with `encType 0` are effectively plaintext |
| Credential reuse | One password covered web app and system account |
| Container escape | Deploy forwarded user-controlled paths to the Docker API; Docker resolved `xz` from the container overlay and ran it as host root |

## 6. Defensive takeaways

Patch the SSH/musl combination; lock accounts explicitly rather than relying on `*`; use key-only SSH and MFA; keep browser credential stores off service hosts; constrain deploy extraction paths; patch Docker; drop `CAP_SYS_ADMIN` and prefer rootless daemons. Detect long-password SSH attempts, unusual system-account logins, deploys targeting `/`, and daemon-spawned shells.

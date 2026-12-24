# ShellForSell :  WRITEUP.md
# HTB Easy Sherlock / WordPress wp2shell Compromise :  Technical Deep-Dive

**Challenge:** ShellForSell (HTB Sherlock)
**URL:** https://app.hackthebox.com/sherlocks/ShellForSell
**Difficulty:** Easy (4.7 / 26 ratings)
**XP:** 591
**Target:** `admsrv01.htb` (UTC) :  Apache2 + nginx + PHP 8.1 + MySQL 8.0 + WordPress
**Status:** SOLVED :  all 14 tasks answered

---

## 1. Evidence Acquisition

The challenge delivers `ShellForSell.zip` (pw: `hacktheblue`) containing `ShellForSell/uac-admsrv01.tar.gz` (~405 MB UAC triage image). Extraction:

```bash
mkdir -p /home/scop/.hermes/cache/scratch/shellforsell
cd /home/scop/.hermes/cache/scratch/shellforsell
unzip -o -P hacktheblue /home/scop/Downloads/ShellForSell.zip
tar xzf ShellForSell/uac-admsrv01.tar.gz
```

Image layout (Linux root filesystem):
```
[root]/var/log/apache2/access.log.1          # attacker HTTP traffic
[root]/var/log/apache2/access.log.2.gz       # rotated HTTP traffic
[root]/var/log/auth.log                      # SSH logins
[root]/var/www/html/wordpress/wp-content/debug.log   # PHP/SQLi/webshell errors
[root]/root/.bash_history                    # attacker SSH session commands
[root]/root/.ssh/authorized_keys             # persistence key (comment root@kali)
bodyfile/bodyfile.txt                        # TSK bodyfile (MAC times)
[root]/etc/passwd                            # root, cyberjunkie(1000), maintenance(1001)
```

---

## 2. Task 1 :  Enumeration Start

**Answer:** `2026-07-31 09:09:22`

The first request from attacker `192.168.72.131` (WPScan, WordPress UA):
```
31/Jul/2026:09:09:22 GET / 200
```
Corroborated by `debug.log` PHP Notice (XML extension unavailable) at `09:09:23`.

---

## 3. Task 2 :  Credential-Stuffing Count

**Answer:** `45`

`POST /wp-login.php` storm from `192.168.72.131`:
- 15 attempts at `09:10:04`
- 25 attempts at `09:10:05`
- 5 attempts at `09:10:06`

Total storm = 45. (47 total wp-login POSTs from this IP; the remaining 2 at `09:16:04`/`09:16:20` are successful admin logins *after* exploitation, not stuffing.)

---

## 4. Task 3 :  Chained CVEs

**Answer:** `CVE-2026-60137, CVE-2026-63030` (ascending)

`debug.log` shows the exploit path:
```
WP_REST_Server->serve_batch_request_v1
  WP_REST_Posts_Controller->get_items
    WP_Query->query, WP_Query->get_posts
WHERE 1=1 AND wp_posts.post_author NOT IN (1) AND 1=0 UNION ALL SELECT ...
```

- **CVE-2026-63030** :  WordPress REST API `/batch/v1` route confusion; lets an unauthenticated request reach the posts `get_items` handler.
- **CVE-2026-60137** :  `WP_Query` `author__not_in` SQL injection (unsanitized scalar string interpolated into raw SQL).

Confirmed against public `wp2shell` advisories (NC4-ALR-2026-000006, Bitdefender, Rapid7, Greenbone): CVE-2026-63030 (batch route confusion, CVSS 9.8) + CVE-2026-60137 (author__not_in SQLi, CVSS 5.9) → pre-auth RCE. Neither alone suffices.

---

## 5. Task 4 :  Vulnerability Exploited

**Answer:** `2026-07-31 09:15:14`

First `/?rest_route=/batch/v1` request from `192.168.72.131` (20 batch requests total), matching `debug.log` warnings at `09:15:14`.

---

## 6. Task 5 :  Spoofed Timestamp

**Answer:** `2020-01-01 00:00:00`

The UNION SELECT injects hex-encoded dates into `post_date`/`post_date_gmt`:
```
0x323032302d30312d30312030303a30303a3030
```
Decoding: `2020-01-01 00:00:00`. The exploit backdates the created post/changeset to evade time-based detection.

---

## 7. Task 6 :  First OS-Level RCE

**Answer:** `2026-07-31 09:16:08`

After creating an administrator and uploading a plugin, the attacker calls the test shell:
```
31/Jul/2026:09:16:08 GET /wp-content/plugins/wp2shell_3bc0ab20/wp2shell_3bc0ab20.php?t=8070d9982f82daefc06aafc6b3cf7e73&c=id   200
```
HTTP 200 confirms OS command execution. The shell is immediately cleaned up (`rm -rf` of its own directory).

---

## 8. Task 7 :  Primary Web Shell Path

**Answer:** `/var/www/html/wordpress/wp-content/plugins/wp2shell_767ea7d9/wp2shell_767ea7d9.php`

Command history via this shell (all HTTP 200):
- `09:16:24` `c=pwd`
- `09:16:32` `cd /var/www/html/wordpress/wp-content/plugins/wp2shell_767ea7d9; uname -a`
- `09:16:46` `cd /; pwd`
- `09:16:49` `cd /; ls -la`
- `09:17:26` `cat /etc/passwd`
- `09:18:26` `ps aux`
- `09:18:38` cleanup (`delete_user=wp2_758d54eed8a9&reassign=1`)

The earlier test shell `wp2shell_3bc0ab20` was removed after `c=id`; `wp2shell_767ea7d9` is the primary shell used for the majority of operations.

---

## 9. Task 8 :  Privileged Login (Password Reuse)

**Answer:** `2026-07-31 09:23:10`

`auth.log`:
```
Accepted password for root from 192.168.72.131 port ... ssh2   # 09:23:10
Accepted password for root from 192.168.72.131 port ... ssh2   # 09:32:06
Accepted password for root from 192.168.72.131 port ... ssh2   # 09:33:41
```
The first interactive root SSH login at `09:23:10` used credentials reused from the WordPress/blog application. `sshd_config` permits root login (`PermitRootLogin yes`).

---

## 10. Task 9 :  Persistence File

**Answer:** `/root/.ssh/authorized_keys`

The attacker appended their SSH public key:
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQC9l0VX90ZcnJC7iUI8NlS78uCX/u8sEtPRS7+ND8aDvxseB6qZLk74VXfxNAXf75PltXQfDvcV6892wrnlPrV0DieiP2R3Zc87IPQtQV9ntfUaSloAkWtgkOtlsf12kId3n07L21hWpeh8jRkHPAlNGSGciA3PEuWZwSC3n54LKtrHrmaIo47XmboG8ExvzETPM9RUunT6zGPR3PUUH7fxI/SxGOMnQ9NFbUWQlF2gT5zW4Ai3otUVSNrDm4O4CqnJy50TTwaxrt+5EHoSzYihIb1XeyOJl73Um8Eo+AaUL8y1mEsg0VKZMw8hPEzSUSbHDmZbPJeF2xuY2dCAXxnQfMPCTwL7nLSZTujy+3MljgeLAk6Kdb0NBvXynrY6vtG1OlxTRjNXEOwVw5JaTiTV0X4HtRGThJuR2hgTT+nYFuO840as4Ce24URDjQwBJpK65NSP3eWAiAtdfs/7nI8YHNH8C7ddqUtrmrzlNn/FAes/X6zlK3owRfoFxLo5bTDac9HFYdbI9KeUX2XMKHd6UYLie35K1uheJhv3t7TqcTgBWZT1LMTe/BfzAtNfW/TfnyjdbVtM7V8zlh+834lw0mIim+PTMd3pRxM1ABjaw5TnVdnnDU5uc8oP/6zYh51pvZs2JktJpKRHtGCEs0PTLmpsNATntPXM5fzbLkJP2w== root@kali
```
`PermitRootLogin yes` in `sshd_config` makes this an effective root backdoor surviving reboot.

---

## 11. Task 10 :  DB Credential-Access File

**Answer:** `/var/www/html/wordpress/wp-config.php`

WPScan enumeration returned `HEAD /wp-config.php → 200`, confirming the config file is reachable. `.bash_history` records:
```
cat /var/www/html/wordpress/wp-config.php
```
This file contains the WordPress database credentials used for the subsequent dump.

---

## 12. Task 11 :  Full DB Dump Command

**Answer:** `mysqldump -u root -p --all-databases > config.sql`

From `/root/.bash_history` (the attacker attempted `mysqldump -u wpuser ...` first, then succeeded with root):
```
mysqldump -u wpuser -p --all-databases > config.sql
mysqldump -u root -p --all-databases > config.sql
ls -la config.sql
```

---

## 13. Task 12 :  Database Dumped

**Answer:** `2026-07-31 09:27:23` (created) / `09:28:40` (completed)

TSK `bodyfile` entry for `/root/config.sql` (1,487,161 bytes):
| Field | Epoch | UTC |
|-------|-------|-----|
| `crtime` (birth) | 1785490043 | `2026-07-31 09:27:23` |
| `mtime`/`ctime` | 1785490120 | `2026-07-31 09:28:40` |
| `atime` | 1785490421 | `2026-07-31 09:33:41` (re-read during SSH login) |

The dump file was deleted before collection (only bodyfile metadata remains); creation time marks when `mysqldump` started writing it.

---

## 14. Task 13 :  WordPress Admin Username

**Answer:** `wp2_758d54eed8a9`

Created via `wp_insert_user` at `09:16:20` (exploit → administrator → plugin upload → primary shell). The cleanup parameter `delete_user=wp2_758d54eed8a9&reassign=1` at `09:18:38` ties this user to the primary shell `wp2shell_767ea7d9`, which performed the majority of operations.

A secondary/test user `wp2_9340b7bbc696` was created at `09:16:04` for the first test shell (`wp2shell_3bc0ab20`, `c=id` at `09:16:08`) and cleaned up immediately.

---

## 15. Task 14 :  Attacker Machine

**Answer:** `root, kali`

SSH public-key comment in `authorized_keys`: `root@kali`. Source IP: `192.168.72.131`.

---

## 16. Full Narrative Timeline (UTC)

| Time | Stage | Detail |
|------|-------|--------|
| `09:09:22` | Recon | WPScan `GET /` from `192.168.72.131` |
| `09:10:04–09:10:06` | Credential stuffing | 45 `POST /wp-login.php` |
| `09:15:14` | Exploit | First `/batch/v1` (CVE-2026-63030 + CVE-2026-60137) |
| `09:16:04` | Escalation | Admin `wp2_9340b7bbc696` created |
| `09:16:05` | Weaponization | Plugin `wp2shell_3bc0ab20` uploaded |
| `09:16:08` | RCE | `c=id` → 200 (first OS command execution) |
| `09:16:20` | Escalation | Admin `wp2_758d54eed8a9` created |
| `09:16:24–09:18:38` | Post-exploitation | Primary shell `wp2shell_767ea7d9` (pwd/uname/ls/cat/ps) |
| `09:23:10` | Pivot | Interactive root SSH (password reuse) |
| `09:27:23` | Exfiltration | `mysqldump --all-databases > config.sql` (created) |
| `09:33:41` | Access | `config.sql` re-read via SSH session |

---

## 17. Remediation

1. Update WordPress to ≥ 6.9.5 / ≥ 7.0.2 (fixes CVE-2026-60137 + CVE-2026-63030).
2. Block unauthenticated access to `/wp-json/batch/v1`; set `DISALLOW_FILE_EDIT`/`DISALLOW_FILE_MODS`.
3. Remove `wp2shell_*` plugins; delete unauthorized admins `wp2_758d54eed8a9`, `wp2_9340b7bbc696`.
4. Rotate all DB credentials from `wp-config.php`; delete `/root/config.sql`.
5. Remove unauthorized keys from `/root/.ssh/authorized_keys`; audit all users; set `PermitRootLogin no`; enforce SSH keys + unique passwords.
6. Deploy file-integrity monitoring on `wp-config.php`, `wp-content/plugins/`, and SSH key files.

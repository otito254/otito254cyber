# ShellForSell :  RUNBOOK.md
# HTB Easy Sherlock / WordPress wp2shell Compromise Lab

**Challenge:** ShellForSell (HTB Sherlock)
**URL:** https://app.hackthebox.com/sherlocks/ShellForSell
**Difficulty:** Easy (4.7 / 26 ratings)
**XP:** 591
**Account:** ktito254
**Status:** SOLVED :  all 14 tasks answered
**Archive:** `/home/scop/Downloads/ShellForSell.zip` (pw: `hacktheblue`)
**Image:** `ShellForSell/uac-admsrv01.tar.gz` (UAC triage of `admsrv01.htb`)
**Extracted to:** `/home/scop/.hermes/cache/scratch/shellforsell/`
**Target timezone:** UTC

---

## 1. Situation

Alliance Systems' internal server `admsrv01.htb` runs Apache2 + nginx + PHP 8.1 + MySQL 8.0 + WordPress at `/var/www/html/wordpress`. A UAC triage image was provided after the incident; live artifacts were no longer trustworthy, so the investigation is entirely **offline artifact analysis** of the disk image.

Attacker infrastructure observed in logs:
| Role | IP | User Agent | Purpose |
|------|-----|------------|---------|
| Attacker automation | `192.168.72.131` | `wp2shell`/Python | enumeration, credential stuffing, SQLi exploit, shell upload, RCE |
| Browser (admin session) | `192.168.72.88` | Edg/Chrome | authenticated wp-admin activity post-exploit |
| Server self-ping | `192.168.72.164` | WordPress cron | `HEAD /wp-config.php` (200) |
| External scanner | `192.168.72.101` | various | unrelated baseline traffic |

---

## 2. Evidence Acquisition

```bash
# 1. Unzip the challenge archive (password: hacktheblue)
mkdir -p /home/scop/.hermes/cache/scratch/shellforsell
cd /home/scop/.hermes/cache/scratch/shellforsell
unzip -o -P hacktheblue /home/scop/Downloads/ShellForSell.zip

# 2. Extract the UAC triage image
tar xzf ShellForSell/uac-admsrv01.tar.gz

# Resulting layout
[root]/                    # Linux root filesystem image
[root]/var/log/apache2/access.log.1      # attacker HTTP traffic
[root]/var/log/apache2/access.log.2.gz   # rotated HTTP traffic
[root]/var/log/auth.log                  # SSH logins
[root]/var/www/html/wordpress/wp-content/debug.log   # PHP/SQLi/wpshell errors
[root]/root/.bash_history                # attacker SSH session commands
[root]/root/.ssh/authorized_keys         # attacker persistence key (root@kali)
bodyfile/bodyfile.txt                    # TSK bodyfile (MAC times)
```

---

## 3. Task-by-Task Solution

### Task 1 :  When did enumeration start?
**Answer:** `2026-07-31 09:09:22`

First request from attacker `192.168.72.131` (WPScan):
```
31/Jul/2026:09:09:22 GET /   200   (WordPress UA)
```
Corroborated by `debug.log` XML-extension notice at `09:09:23`.

### Task 2 :  Credential-stuffing attempts
**Answer:** `45`

`POST /wp-login.php` storm from `192.168.72.131` between `09:10:04` and `09:10:06` (15 @ 04s + 25 @ 05s + 5 @ 06s). The 47th/48th wp-login POSTs at `09:16:04`/`09:16:20` are successful admin logins *after* exploitation, not stuffing.

### Task 3 :  Chained CVEs (ascending)
**Answer:** `CVE-2026-60137, CVE-2026-63030`

- `CVE-2026-63030` :  WordPress REST API `/batch/v1` route confusion (pre-auth reach)
- `CVE-2026-60137` :  `WP_Query` `author__not_in` SQL injection

`debug.log` shows the batch request `serve_batch_request_v1` → `post_author NOT IN (1) AND 1=0 UNION ALL SELECT ...` and `WP_REST_Posts_Controller->get_items` → `WP_Query->get_posts`. Confirmed by public `wp2shell` advisories.

### Task 4 :  When was the vulnerability exploited?
**Answer:** `2026-07-31 09:15:14`

First `/?rest_route=/batch/v1` (20 batch requests total) from `192.168.72.131`.

### Task 5 :  Spoofed timestamp value
**Answer:** `2020-01-01 00:00:00`

Hex `0x323032302d30312d30312030303a30303a3030` injected as `post_date`/`post_date_gmt` in the UNION SELECT (decode → `2020-01-01 00:00:00`).

### Task 6 :  First OS-level RCE
**Answer:** `2026-07-31 09:16:08`

```
31/Jul/2026:09:16:08 GET /wp-content/plugins/wp2shell_3bc0ab20/wp2shell_3bc0ab20.php?t=...&c=id   200
```

### Task 7 :  Primary web shell path
**Answer:** `/var/www/html/wordpress/wp-content/plugins/wp2shell_767ea7d9/wp2shell_767ea7d9.php`

Used for `pwd`, `uname -a`, `ls -la`, `cat /etc/passwd`, `ps aux` (majority of operations). First shell `wp2shell_3bc0ab20` was a test shell removed immediately after `c=id`.

### Task 8 :  Privileged login (password reuse)
**Answer:** `2026-07-31 09:23:10`

`auth.log`: `Accepted password for root from 192.168.72.131` (blog credentials reused for SSH). Followed by logins at `09:32:06` and `09:33:41`.

### Task 9 :  Persistence file
**Answer:** `/root/.ssh/authorized_keys`

Attacker added their SSH public key (comment `root@kali`) for persistent root access. `sshd_config`: `PermitRootLogin yes`.

### Task 10 :  DB credential-access file
**Answer:** `/var/www/html/wordpress/wp-config.php`

`WPScan` got `HEAD /wp-config.php → 200`; `.bash_history` shows `cat /var/www/html/wordpress/wp-config.php`.

### Task 11 :  Full DB dump command
**Answer:** `mysqldump -u root -p --all-databases > config.sql`

From `.bash_history` (the `wpuser` attempt preceded it; root dump succeeded).

### Task 12 :  When was the database dumped?
**Answer:** `2026-07-31 09:27:23` (created) / `09:28:40` (completed)

TSK `bodyfile` for `/root/config.sql` (1.4 MB):
- `crtime` (birth/created) = `1785490043` → `2026-07-31 09:27:23 UTC`
- `mtime`/`ctime` = `1785490120` → `09:28:40 UTC`
- `atime` = `1785490421` → `09:33:41 UTC` (re-read during SSH login)

### Task 13 :  WordPress admin username
**Answer:** `wp2_758d54eed8a9`

Created via `wp_insert_user` at `09:16:20` (exploit → admin → plugin upload). Shell `wp2shell_767ea7d9` used for majority of operations; cleanup param `delete_user=wp2_758d54eed8a9&reassign=1` at `09:18:38`. (Secondary/test user `wp2_9340b7bbc696` created at `09:16:04` for the first test shell.)

### Task 14 :  Attacker machine user, hostname
**Answer:** `root, kali`

SSH public-key comment in `authorized_keys`: `root@kali`; source IP `192.168.72.131`.

---

## 4. Answers Summary (for submission)

| # | Task | Answer |
|---|------|--------|
| 1 | Enumeration start | `2026-07-31 09:09:22` |
| 2 | Credential-stuffing attempts | `45` |
| 3 | Chained CVEs (ascending) | `CVE-2026-60137, CVE-2026-63030` |
| 4 | Vulnerability exploited | `2026-07-31 09:15:14` |
| 5 | Spoofed timestamp | `2020-01-01 00:00:00` |
| 6 | First OS-level RCE | `2026-07-31 09:16:08` |
| 7 | Primary web shell path | `/var/www/html/wordpress/wp-content/plugins/wp2shell_767ea7d9/wp2shell_767ea7d9.php` |
| 8 | Privileged login | `2026-07-31 09:23:10` |
| 9 | Persistence file | `/root/.ssh/authorized_keys` |
| 10 | DB credential-access file | `/var/www/html/wordpress/wp-config.php` |
| 11 | DB dump command | `mysqldump -u root -p --all-databases > config.sql` |
| 12 | Database dumped | `2026-07-31 09:27:23` |
| 13 | WordPress admin username | `wp2_758d54eed8a9` |
| 14 | Attacker user, hostname | `root, kali` |

---

## 5. Remediation Recommendations

1. **WordPress:** update to ≥ 6.9.5 / ≥ 7.0.2 (patches CVE-2026-60137 + CVE-2026-63030); restrict unauthenticated access to `/wp-json/batch/v1`; disable file editing (`DISALLOW_FILE_EDIT`).
2. **Credentials:** rotate all WordPress and system passwords; enforce unique passwords per service; disable `PermitRootLogin`; switch to SSH keys only.
3. **Persistence:** remove unauthorized keys from `/root/.ssh/authorized_keys`; audit `authorized_keys` across all users.
4. **Database:** restrict `mysqldump`/DB access; rotate DB credentials exposed via `wp-config.php`; remove `/root/config.sql`.
5. **Web shell:** delete `wp2shell_*` plugin directories; scan `wp-content/plugins` for unauthorized plugins; restore WordPress core from clean source.

---

## 6. Key Lessons

- Offline triage images preserve evidence (logs, bodyfile, bash_history) that live response loses.
- Correlate across sources: Apache logs (timeline), `debug.log` (exploit mechanics), `.bash_history` (attacker intent), `bodyfile` (MAC times), `authorized_keys` (persistence + identity).
- The `wp2shell` chain needs both CVEs :  neither alone gives pre-auth RCE.
- A `200` on `wp-config.php` via WPScan means DB credentials are already exposed.
